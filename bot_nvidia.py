import logging
import requests
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# ===== YOUR KEYS =====
TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
NVIDIA_API_KEY = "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"
# ====================

# Initialize NVIDIA client (OpenAI-compatible)
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=NVIDIA_API_KEY
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_web(query):
    """Real-time web search using DuckDuckGo (free, no API key needed)"""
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
        # Build the full prompt
        if search_context:
            full_prompt = f"""Please answer the user's question based on these live search results:

{search_context}

User question: {prompt}

Give a clear, complete, and educational answer. If the search results don't fully answer the question, add your own knowledge."""
        else:
            full_prompt = prompt

        # Call NVIDIA API
        completion = client.chat.completions.create(
            model="meta/llama-3.1-70b-instruct",  # Powerful free model
            messages=[
                {"role": "system", "content": "You are a knowledgeable teacher. Provide clear, educational responses."},
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
        )
        
        return completion.choices[0].message.content
        
    except Exception as e:
        logger.error(f"NVIDIA API error: {e}")
        return None

def get_fallback_response(query):
    """Ultimate fallback if everything fails"""
    fallbacks = {
        "python": "🐍 Python is a high-level programming language used for web development, data science, and AI.",
        "javascript": "🌐 JavaScript makes websites interactive. It's essential for front-end development.",
        "machine learning": "🤖 Machine Learning is a subset of AI where computers learn from data.",
        "ai": "🧠 Artificial Intelligence simulates human intelligence in machines.",
        "recursion": "🔄 Recursion is a function that calls itself. Used for tree traversal and more.",
    }
    
    q_lower = query.lower()
    for topic, response in fallbacks.items():
        if topic in q_lower:
            return response
    
    # Generic fallback with web search
    search_results = search_web(query)
    if search_results:
        return f"🔍 Here's what I found online:\n\n{search_results[:600]}..."
    
    return "I couldn't find specific information on that. Please try rephrasing your question."

# ===== TELEGRAM HANDLERS =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Universal Answer Bot (NVIDIA AI)*\n"
        "Powered by NVIDIA Llama 3.1 70B 🚀\n\n"
        "Commands:\n"
        "`/ask What is Python?` – Search & answer\n"
        "`/quiz Python` – Generate a quiz\n"
        "`/explain recursion` – Detailed explanation\n\n"
        "Or just send me any question!",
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
    msg = await update.message.reply_text(f"📝 Creating quiz on *{topic}* using NVIDIA AI...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        # Search for topic information
        search_results = search_web(f"{topic} basics")
        
        prompt = f"Create 3 multiple-choice questions about {topic} with answers and explanations."
        if search_results:
            prompt = f"Based on this info:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_nvidia_response(prompt)
        
        if response:
            await msg.edit_text(f"📝 *Quiz: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            # Fallback
            await msg.edit_text(
                f"📝 *Quiz: {topic}*\n\n"
                f"1. What is {topic}?\n"
                f"2. Why is {topic} important?\n"
                f"3. How do you use {topic}?\n\n"
                f"💡 Try searching online for detailed answers!",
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
    msg = await update.message.reply_text(f"🔍 Explaining *{topic}* using NVIDIA AI...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        # Search for topic information
        search_results = search_web(f"{topic} explanation")
        
        prompt = f"Explain '{topic}' clearly with definition, real-world example, and analogy."
        if search_results:
            prompt = f"Based on this info:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_nvidia_response(prompt)
        
        if response:
            await msg.edit_text(f"📖 *Explanation: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            # Simple fallback
            await msg.edit_text(
                f"📖 *{topic}*\n\n"
                f"{topic} is an important concept. For more detailed information, "
                f"try searching online or ask a specific question.",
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
        
        # 2. Get AI response using NVIDIA
        response = get_nvidia_response(query, search_results)
        
        # 3. If NVIDIA fails, use fallback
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
        await update.message.reply_text("Please try again with a simpler question.")

def main():
    print("=" * 60)
    print("🤖 NVIDIA AI TELEGRAM BOT")
    print("=" * 60)
    print("✅ Using NVIDIA Llama 3.1 70B")
    print("✅ Real-time web search via DuckDuckGo")
    print("✅ Fallback responses ready")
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
