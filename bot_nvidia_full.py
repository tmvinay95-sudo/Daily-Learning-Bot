import logging
import requests
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ===== YOUR KEYS =====
TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
NVIDIA_API_KEY = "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"
# ====================

# Initialize NVIDIA client
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=NVIDIA_API_KEY
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_web(query):
    """Real-time web search using DuckDuckGo (free)"""
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        import subprocess, sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "duckduckgo-search"])
        from duckduckgo_search import DDGS
    
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if results:
                context = "\n\n".join([
                    f"Title: {r.get('title', '')}\nSnippet: {r.get('body', '')}"
                    for r in results
                ])
                return context
            return None
    except Exception as e:
        logger.error(f"Search error: {e}")
        return None

def get_nvidia_response(prompt, search_context=None):
    """Get response from NVIDIA AI"""
    try:
        if search_context:
            full_prompt = f"""Please answer based on these live search results:

{search_context}

Question: {prompt}

Give a clear, complete answer."""
        else:
            full_prompt = prompt

        completion = client.chat.completions.create(
            model="meta/llama-3.1-70b-instruct",
            messages=[
                {"role": "system", "content": "You are a knowledgeable teacher. Provide clear, helpful responses."},
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
        )
        
        return completion.choices[0].message.content
        
    except Exception as e:
        logger.error(f"NVIDIA error: {e}")
        return None

def get_fallback_response(query):
    """Fallback if NVIDIA fails"""
    search_results = search_web(query)
    if search_results:
        return f"🔍 Here's what I found:\n\n{search_results[:600]}"
    return "I couldn't find information on that. Please try rephrasing."

# ===== TELEGRAM COMMANDS =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *NVIDIA AI Learning Bot*\n"
        "Powered by Llama 3.1 70B 🚀\n\n"
        "Commands:\n"
        "`/ask What is Python?` – Search & answer\n"
        "`/quiz Python` – Generate a quiz\n"
        "`/explain recursion` – Get explanation\n\n"
        "Or just send any question!",
        parse_mode='Markdown'
    )

async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: `/ask What is Python?`", parse_mode='Markdown')
        return
    query = " ".join(context.args)
    await process_question(update, query)

async def quiz_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: `/quiz Python`", parse_mode='Markdown')
        return
    
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"📝 Creating quiz on *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        search_results = search_web(f"{topic} basics")
        prompt = f"Create 3 multiple-choice questions about {topic} with answers and explanations."
        if search_results:
            prompt = f"Based on this info:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_nvidia_response(prompt)
        
        if response:
            await msg.edit_text(f"📝 *Quiz: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            await msg.edit_text(
                f"📝 *Quiz: {topic}*\n\n"
                f"1. What is {topic}?\n"
                f"2. How is {topic} used?\n"
                f"3. Why is {topic} important?\n\n"
                f"💡 Use `/ask` for detailed answers!",
                parse_mode='Markdown'
            )
            
    except Exception as e:
        logger.error(f"Quiz error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def explain_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: `/explain recursion`", parse_mode='Markdown')
        return
    
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"🔍 Explaining *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        search_results = search_web(f"{topic} explanation")
        prompt = f"Explain '{topic}' simply with definition, example, and analogy."
        if search_results:
            prompt = f"Based on this info:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_nvidia_response(prompt)
        
        if response:
            await msg.edit_text(f"📖 *Explanation: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            await msg.edit_text(
                f"📖 *{topic}*\n\n"
                f"Try searching online for detailed information about {topic}.",
                parse_mode='Markdown'
            )
            
    except Exception as e:
        logger.error(f"Explain error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    await process_question(update, query)

async def process_question(update: Update, query: str):
    msg = await update.message.reply_text(f"🔍 Searching for: *{query}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        # 1. Search the web
        search_results = search_web(query)
        
        # 2. Get NVIDIA AI response
        response = get_nvidia_response(query, search_results)
        
        # 3. Fallback if NVIDIA fails
        if not response:
            response = get_fallback_response(query)
        
        # 4. Send response
        if len(response) > 4000:
            parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
            await msg.edit_text(f"✅ *Answer*\n\n{parts[0]}", parse_mode='Markdown')
            for part in parts[1:]:
                await update.message.reply_text(part)
        else:
            await msg.edit_text(f"✅ *Answer*\n\n{response}", parse_mode='Markdown')
            
    except Exception as e:
        logger.error(f"Processing error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

def main():
    print("=" * 60)
    print("🤖 NVIDIA AI TELEGRAM BOT (FULL VERSION)")
    print("=" * 60)
    print("✅ Using Llama 3.1 70B")
    print("✅ Real-time web search")
    print("✅ Quizzes & explanations")
    print("=" * 60)
    print("\n📱 Commands:")
    print("   /ask What is Python?")
    print("   /quiz Python")
    print("   /explain recursion")
    print("   Or just send any question")
    print("\nPress Ctrl+C to stop\n")
    
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ask", ask_command))
    app.add_handler(CommandHandler("quiz", quiz_command))
    app.add_handler(CommandHandler("explain", explain_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ Bot is running! Go test it on Telegram!")
    app.run_polling()

if __name__ == "__main__":
    main()
