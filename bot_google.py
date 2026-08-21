import logging
import requests
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def get_google_ai_response(prompt):
    """Get response from Google models via OpenRouter (FREE)"""
    try:
        # Using OpenRouter with Google's free models
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "HTTP-Referer": "https://localhost:3000",  # Required for OpenRouter
                "X-Title": "Learning Bot"
            },
            json={
                "model": "google/gemini-2.0-flash-exp:free",  # Google's free model
                "messages": [
                    {
                        "role": "system", 
                        "content": "You are a knowledgeable teacher. Provide clear, educational, and detailed responses."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "max_tokens": 800,
                "temperature": 0.7
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Got response from Google AI")
            return data['choices'][0]['message']['content']
        else:
            logger.error(f"API Error: {response.status_code} - {response.text[:100]}")
            # Try fallback to another Google model
            return get_fallback_response(prompt)
            
    except requests.exceptions.Timeout:
        return "⏰ Request timed out. Please try again."
    except Exception as e:
        logger.error(f"Error: {e}")
        return get_fallback_response(prompt)

def get_fallback_response(prompt):
    """Fallback using different free models"""
    try:
        # Try other free models including Google
        models = [
            "google/palm-2-chat-bison:free",
            "meta-llama/llama-3.2-3b-instruct:free",
            "microsoft/phi-3-mini-128k-instruct:free"
        ]
        
        for model in models:
            try:
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://localhost:3000"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ],
                        "max_tokens": 500,
                    },
                    timeout=20
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"✅ Got response from {model}")
                    return data['choices'][0]['message']['content']
            except:
                continue
        
        return "I'm having trouble generating a response. Please try again in a moment."
        
    except Exception as e:
        return f"Error: {str(e)[:100]}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎓 *Welcome to Google AI Learning Bot!*\n\n"
        "I'm powered by Google's AI models (FREE via OpenRouter)\n\n"
        "Try these commands:\n"
        "`/lesson Python` - Get a detailed lesson\n"
        "`/quiz Python` - Take a practice quiz\n"
        "`/explain recursion` - Get a simple explanation\n\n"
        "Or just ask me anything!\n\n"
        "✨ *Powered by Google Gemini AI*",
        parse_mode='Markdown'
    )

async def lesson(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "📚 Please provide a topic.\nExample: `/lesson Python`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"📚 Lesson requested: {topic}")
    
    msg = await update.message.reply_text(f"📚 Creating lesson on *{topic}* using Google AI...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Create a comprehensive, detailed lesson about {topic}.

Format your response with these sections:

📖 **INTRODUCTION**
(Explain what it is and why it matters - 3-4 sentences)

🔑 **KEY CONCEPTS** (4-5 concepts with brief explanations)
• Concept 1: Explanation
• Concept 2: Explanation
• Concept 3: Explanation
• Concept 4: Explanation

💡 **PRACTICAL EXAMPLE**
(A real-world example with clear explanation)

📝 **SUMMARY**
(Quick recap of key takeaways)

Make it engaging, educational, and easy to understand for beginners."""
        
        response = get_google_ai_response(prompt)
        
        await msg.edit_text(
            f"📚 *Lesson: {topic}*\n\n{response}",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Lesson sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Lesson error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}\n\nPlease try again.")

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "📝 Please provide a topic.\nExample: `/quiz Python`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"📝 Quiz requested: {topic}")
    
    msg = await update.message.reply_text(f"📝 Creating quiz on *{topic}* using Google AI...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Create 3 challenging multiple-choice questions about {topic}.

Format each question clearly:
**Q1:** [Question]
A) Option A
B) Option B
C) Option C
D) Option D
*Answer:* [Correct letter]
*Explanation:* [Why this is correct]

Make questions test understanding, not just memorization."""
        
        response = get_google_ai_response(prompt)
        
        await msg.edit_text(
            f"📝 *Quiz: {topic}*\n\n{response}\n\nGood luck! 🍀",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Quiz sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Quiz error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

async def explain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a concept.\nExample: `/explain recursion`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"❓ Explain requested: {topic}")
    
    msg = await update.message.reply_text(f"❓ Explaining *{topic}* using Google AI...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Explain the concept of "{topic}" in simple, clear terms.

Structure your explanation:
1. **Simple Definition:** What it is in one sentence
2. **Analogy:** A real-world comparison
3. **How it Works:** Break down the key parts
4. **Example:** Show it in action
5. **Summary:** Quick recap

Make it beginner-friendly and use everyday examples."""
        
        response = get_google_ai_response(prompt)
        
        await msg.edit_text(
            f"❓ *Explanation: {topic}*\n\n{response}",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Explanation sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Explain error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    logger.info(f"💬 User message: {user_message}")
    
    msg = await update.message.reply_text(
        f"🤔 Let me ask Google AI about: *{user_message}*",
        parse_mode='Markdown'
    )
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Answer this question clearly and educationally: {user_message}

Make your response:
1. Start with a direct answer
2. Add context and explanation
3. Include an example if helpful
4. End with a summary

Keep it beginner-friendly."""
        
        response = get_google_ai_response(prompt)
        await msg.edit_text(response)
        logger.info(f"✅ Response sent")
        
    except Exception as e:
        logger.error(f"❌ Message error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

def main():
    print("=" * 60)
    print("🤖 GOOGLE AI LEARNING BOT")
    print("=" * 60)
    print("✅ Powered by Google Gemini (FREE via OpenRouter)")
    print("📱 Bot: Your Learning Bot")
    print("=" * 60)
    print("\n📱 Test these commands on Telegram:")
    print("   /lesson Python - Get AI-generated lesson")
    print("   /quiz Python - Get AI-generated quiz")
    print("   /explain recursion - Get AI explanation")
    print("   What is AI? - Ask anything!")
    print("\n⚠️  First request may take 5-10 seconds")
    print("Press Ctrl+C to stop\n")
    
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("lesson", lesson))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("explain", explain))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    app.run_polling()

if __name__ == "__main__":
    main()
