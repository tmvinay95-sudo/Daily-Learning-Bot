import logging
import requests
import json
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ===== YOUR TELEGRAM TOKEN ONLY =====
TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
# ====================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_web(query):
    """Real-time web search using DuckDuckGo (free, no API key)"""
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

def get_ai_response(prompt, search_context=None):
    """Get AI response using Hugging Face (FREE, no API key)"""
    try:
        # Use Hugging Face inference API (no key needed for these models)
        url = "https://api-inference.huggingface.co/models/google/flan-t5-large"
        
        if search_context:
            full_prompt = f"""Based on this information:
{search_context}

Answer this question: {prompt}

Give a clear, detailed answer."""
        else:
            full_prompt = f"Answer this clearly and informatively: {prompt}"
        
        # Try with Flan-T5 first
        response = requests.post(
            url,
            json={
                "inputs": full_prompt,
                "parameters": {
                    "max_length": 300,
                    "temperature": 0.7,
                    "do_sample": True
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                result = data[0].get('generated_text', '')
                if result and len(result) > 10:
                    return result
        
        # Fallback: Try a different model
        url2 = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        response2 = requests.post(
            url2,
            json={"inputs": prompt},
            timeout=30
        )
        
        if response2.status_code == 200:
            data = response2.json()
            if isinstance(data, list) and len(data) > 0:
                result = data[0].get('generated_text', '')
                if result and len(result) > 10:
                    return result
        
        return None
        
    except Exception as e:
        logger.error(f"AI error: {e}")
        return None

def get_answer_with_fallback(query):
    """Get answer with fallback - always returns something"""
    
    # 1. Try web search + AI
    search_results = search_web(query)
    ai_response = get_ai_response(query, search_results)
    
    if ai_response:
        return ai_response
    
    # 2. If AI fails, return search results directly
    if search_results:
        return f"🔍 Here's what I found online:\n\n{search_results[:800]}"
    
    # 3. Ultimate fallback
    return "I couldn't find specific information on that. Please try rephrasing your question or ask about topics like: Python, JavaScript, AI, Machine Learning."

# ===== TELEGRAM HANDLERS =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Universal Answer Bot*\n"
        "I search the web and use AI to answer ANY question!\n\n"
        "Commands:\n"
        "`/ask What is Python?`\n"
        "`/quiz Python`\n"
        "`/explain recursion`\n\n"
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
    msg = await update.message.reply_text(f"📝 Creating quiz on *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        search_results = search_web(f"{topic} basics")
        prompt = f"Create 3 multiple-choice questions about {topic} with answers and explanations."
        
        if search_results:
            prompt = f"Based on these search results:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_ai_response(prompt)
        
        if response:
            await msg.edit_text(f"📝 *Quiz: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            await msg.edit_text(f"📝 *Quiz: {topic}*\n\nHere are some basic questions about {topic}:\n1. What is {topic}?\n2. Why is {topic} important?\n3. How do you use {topic}?", parse_mode='Markdown')
            
    except Exception as e:
        logger.error(f"Quiz error: {e}")
        await msg.edit_text(f"❌ Error. Please try again.")

async def explain_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: `/explain recursion`", parse_mode='Markdown')
        return
    
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"🔍 Explaining *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        search_results = search_web(f"{topic} explanation")
        prompt = f"Explain {topic} clearly with definition, example, and analogy."
        
        if search_results:
            prompt = f"Based on these search results:\n{search_results[:500]}\n\n{prompt}"
        
        response = get_ai_response(prompt)
        
        if response:
            await msg.edit_text(f"📖 *Explanation: {topic}*\n\n{response}", parse_mode='Markdown')
        else:
            # Simple fallback explanation
            await msg.edit_text(
                f"📖 *{topic}*\n\n"
                f"{topic} is an important concept. "
                f"Try searching for '{topic}' online for more detailed information.",
                parse_mode='Markdown'
            )
            
    except Exception as e:
        logger.error(f"Explain error: {e}")
        await msg.edit_text(f"❌ Error. Please try again.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    await process_question(update, query)

async def process_question(update: Update, query: str):
    msg = await update.message.reply_text(f"🔍 Searching for: *{query}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        # Get answer
        answer = get_answer_with_fallback(query)
        
        # Split long messages
        if len(answer) > 4000:
            parts = [answer[i:i+4000] for i in range(0, len(answer), 4000)]
            await msg.edit_text(f"✅ *Answer*\n\n{parts[0]}", parse_mode='Markdown')
            for part in parts[1:]:
                await update.message.reply_text(part)
        else:
            await msg.edit_text(f"✅ *Answer*\n\n{answer}", parse_mode='Markdown')
            
    except Exception as e:
        logger.error(f"Processing error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")
        await update.message.reply_text("Please try rephrasing your question.")

def main():
    print("=" * 60)
    print("🤖 UNIVERSAL ANSWER BOT")
    print("=" * 60)
    print("✅ Uses FREE Hugging Face AI (no API key needed)")
    print("✅ Uses DuckDuckGo for real-time search")
    print("✅ Answer ANY question")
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
