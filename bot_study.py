import logging
import time
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
NVIDIA_API_KEY = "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"

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=NVIDIA_API_KEY)

logging.basicConfig(level=logging.INFO)

# ===== STUDY-ONLY SYSTEM PROMPT =====
STUDY_PROMPT = """You are a helpful study assistant.  
- ONLY answer questions related to education, learning, academics, science, history, mathematics, languages, or general knowledge.  
- If a question is NOT study‑related (e.g., politics, personal opinions, entertainment, NSFW, or anything off‑topic), respond with:  
  "I'm here to help with study topics only. Please ask something educational."  
- Keep answers clear, concise, and educational.  
- If the user asks for a quiz or explanation, provide it in a structured way.  
- Do NOT give advice on personal, legal, medical, or financial matters.  
- Do NOT engage in political or controversial discussions.  
- Your tone should be encouraging and supportive."""

def search_web(query):
    """Quick real‑time search (optional – used for educational topics)"""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if results:
                return "\n".join([r.get('body', '') for r in results])
    except:
        pass
    return None

def get_educational_response(prompt, search_context=None):
    """Get response from NVIDIA AI with strict study‑only filter"""
    full_prompt = prompt
    if search_context:
        full_prompt = f"Based on this educational info:\n{search_context}\n\nQuestion: {prompt}"

    try:
        completion = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            messages=[
                {"role": "system", "content": STUDY_PROMPT},
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.5,   # Lower randomness for consistency
            max_tokens=500,
        )
        return completion.choices[0].message.content
    except Exception as e:
        logging.error(f"NVIDIA error: {e}")
        return "I'm having trouble connecting. Please try again later."

# ===== TELEGRAM HANDLERS =====

async def start(update, context):
    await update.message.reply_text(
        "📚 *Study Assistant Bot*\n"
        "I help with educational topics only.\n\n"
        "Commands:\n"
        "`/ask What is photosynthesis?` – Get an answer\n"
        "`/quiz History` – Take a quiz\n"
        "`/explain Quantum Mechanics` – Get an explanation\n\n"
        "Ask me anything school‑related!",
        parse_mode='Markdown'
    )

async def ask_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/ask What is the water cycle?`")
        return
    query = " ".join(context.args)
    await process_question(update, query)

async def quiz_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/quiz Biology`")
        return
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"📝 Generating quiz on *{topic}*...", parse_mode='Markdown')
    prompt = f"Create 3 multiple‑choice questions about {topic} with answers and explanations."
    response = get_educational_response(prompt)
    await msg.edit_text(f"📝 *Quiz: {topic}*\n\n{response}", parse_mode='Markdown')

async def explain_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/explain DNA replication`")
        return
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"🔍 Explaining *{topic}*...", parse_mode='Markdown')
    prompt = f"Explain {topic} clearly with definition, example, and analogy."
    response = get_educational_response(prompt)
    await msg.edit_text(f"📖 *{topic}*\n\n{response}", parse_mode='Markdown')

async def handle_message(update, context):
    query = update.message.text
    await process_question(update, query)

async def process_question(update, query):
    msg = await update.message.reply_text("🔍 Thinking...")
    # Optional: search only for complex queries
    search_context = None
    if len(query.split()) > 3:
        search_context = search_web(query)
    response = get_educational_response(query, search_context)
    await msg.edit_text(response)

def main():
    print("=" * 60)
    print("📚 STUDY‑ONLY BOT (Powered by NVIDIA AI)")
    print("=" * 60)
    print("✅ Only answers educational questions.")
    print("❌ Refuses off‑topic queries.")
    print("Commands: /ask, /quiz, /explain")
    print("Press Ctrl+C to stop\n")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ask", ask_command))
    app.add_handler(CommandHandler("quiz", quiz_command))
    app.add_handler(CommandHandler("explain", explain_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ Bot is running!")
    app.run_polling()

if __name__ == "__main__":
    main()
