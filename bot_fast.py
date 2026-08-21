import logging
import requests
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import time

TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
NVIDIA_API_KEY = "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"

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=NVIDIA_API_KEY)

logging.basicConfig(level=logging.INFO)

# Simple cache for recent searches (optional)
cache = {}

def search_web(query):
    """Quick search – returns early if cached"""
    if query in cache:
        return cache[query]
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if results:
                context = "\n".join([r.get('body', '') for r in results])
                cache[query] = context
                return context
    except:
        pass
    return None

def get_nvidia_response(prompt, search_context=None):
    """Faster response using 8B model"""
    start = time.time()
    full_prompt = prompt
    if search_context:
        full_prompt = f"Based on: {search_context}\n\nAnswer: {prompt}"

    try:
        completion = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",  # Faster than 70B
            messages=[{"role": "user", "content": full_prompt}],
            temperature=0.7,
            max_tokens=400,  # Shorter for speed
        )
        response = completion.choices[0].message.content
        elapsed = time.time() - start
        logging.info(f"Response in {elapsed:.2f}s")
        return response
    except Exception as e:
        logging.error(f"NVIDIA error: {e}")
        return None

async def start(update, context):
    await update.message.reply_text(
        "⚡ *Fast Learning Bot*\n"
        "Quick answers – just ask anything!\n"
        "Commands: /ask, /quiz, /explain",
        parse_mode='Markdown'
    )

async def ask_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/ask Python`")
        return
    query = " ".join(context.args)
    await process(update, query)

async def quiz_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/quiz Python`")
        return
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"📝 Quiz on {topic}...")
    prompt = f"Create 3 quiz questions about {topic} with answers."
    response = get_nvidia_response(prompt)
    await msg.edit_text(response or "Try again.")

async def explain_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/explain recursion`")
        return
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"🔍 Explaining {topic}...")
    prompt = f"Explain {topic} simply with an example."
    response = get_nvidia_response(prompt)
    await msg.edit_text(response or "Try again.")

async def handle_message(update, context):
    await process(update, update.message.text)

async def process(update, query):
    msg = await update.message.reply_text("🔍 Thinking...")
    # Search only if query seems complex (more than 3 words) or starts with "what/how/why"
    search = None
    if len(query.split()) > 3 or any(w in query.lower() for w in ['what', 'how', 'why']):
        search = search_web(query)
    response = get_nvidia_response(query, search)
    if not response:
        response = "I couldn't find an answer. Try rephrasing."
    await msg.edit_text(response)

def main():
    print("⚡ Fast bot starting...")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ask", ask_command))
    app.add_handler(CommandHandler("quiz", quiz_command))
    app.add_handler(CommandHandler("explain", explain_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
