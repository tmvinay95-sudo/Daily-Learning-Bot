import logging
import requests
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ===== YOUR TELEGRAM TOKEN =====
TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"
# ================================

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def get_ai_response(prompt):
    """Get response from OpenRouter using free models"""
    try:
        # List of free models to try (in order of preference)
        models = [
            "google/gemini-2.0-flash-exp:free",
            "microsoft/phi-3-mini-128k-instruct:free",
            "meta-llama/llama-3.2-3b-instruct:free",
            "mistralai/mistral-7b-instruct:free"
        ]
        
        for model in models:
            try:
                logger.info(f"Trying model: {model}")
                
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Content-Type": "application/json",
                        # No API key needed for free models
                    },
                    json={
                        "model": model,
                        "messages": [
                            {
                                "role": "system",
                                "content": "You are a helpful learning assistant. Provide clear, educational responses."
                            },
                            {
                                "role": "user", 
                                "content": prompt
                            }
                        ],
                        "max_tokens": 500,
                        "temperature": 0.7
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if 'choices' in data and len(data['choices']) > 0:
                        result = data['choices'][0]['message']['content']
                        logger.info(f"✅ Response from {model}")
                        return result
                else:
                    logger.warning(f"Model {model} failed with status: {response.status_code}")
                    continue
                    
            except Exception as e:
                logger.warning(f"Model {model} error: {str(e)[:50]}")
                continue
        
        return "I'm having trouble generating a response. Please try again in a moment."
        
    except Exception as e:
        logger.error(f"API Error: {e}")
        return f"Error: {str(e)[:100]}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message"""
    await update.message.reply_text(
        "🎓 *Welcome to Learning Bot!*\n\n"
        "I can help you learn about any topic!\n\n"
        "Try these commands:\n"
        "`/lesson Python` - Get a detailed lesson\n"
        "`/quiz Python` - Take a practice quiz\n"
        "`/explain recursion` - Get a simple explanation\n\n"
        "Or just ask me anything!\n\n"
        "✨ *Powered by OpenRouter AI*",
        parse_mode='Markdown'
    )

async def lesson(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /lesson command"""
    if not context.args:
        await update.message.reply_text(
            "📚 Please provide a topic.\nExample: `/lesson Python`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"📚 Lesson requested: {topic}")
    
    # Send initial message
    msg = await update.message.reply_text(f"📚 Creating lesson on *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Create a comprehensive, beginner-friendly lesson about {topic}.

Format your response with these sections:
📖 INTRODUCTION
(2-3 sentences explaining what this is and why it matters)

🔑 KEY CONCEPTS
• Concept 1: Brief explanation
• Concept 2: Brief explanation
• Concept 3: Brief explanation
• Concept 4: Brief explanation

💡 PRACTICAL EXAMPLE
A real-world example with clear explanation

📝 QUICK SUMMARY
2-3 sentences recapping the most important points

Make it engaging and easy to understand for a complete beginner. Use simple language."""
        
        response = get_ai_response(prompt)
        
        # Send the response
        await msg.edit_text(
            f"📚 *Lesson: {topic}*\n\n{response}",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Lesson sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Lesson error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}\n\nPlease try again with a different topic.")

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /quiz command"""
    if not context.args:
        await update.message.reply_text(
            "📝 Please provide a topic.\nExample: `/quiz Python`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"📝 Quiz requested: {topic}")
    
    msg = await update.message.reply_text(f"📝 Creating quiz on *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Create 3 multiple-choice questions about {topic} to test understanding.

Format each question like this:
**Q1:** [Question]
A) Option A
B) Option B
C) Option C
D) Option D
*Answer:* [Correct letter]
*Explanation:* [Brief explanation of why this is correct]

Make questions clear and test actual understanding, not just memorization."""
        
        response = get_ai_response(prompt)
        
        await msg.edit_text(
            f"📝 *Quiz: {topic}*\n\n{response}\n\nGood luck! 🍀",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Quiz sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Quiz error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

async def explain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /explain command"""
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a concept to explain.\nExample: `/explain recursion`",
            parse_mode='Markdown'
        )
        return
    
    topic = " ".join(context.args)
    logger.info(f"❓ Explain requested: {topic}")
    
    msg = await update.message.reply_text(f"❓ Explaining *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Explain the concept of "{topic}" in simple, clear terms.

Structure your explanation:
1. **Simple Definition:** What it is in one sentence
2. **Analogy:** A real-world comparison to make it relatable
3. **How it Works:** Break down the key parts
4. **Example:** Show it in action
5. **Summary:** Quick recap

Assume the person is a complete beginner. Use examples from everyday life."""
        
        response = get_ai_response(prompt)
        
        await msg.edit_text(
            f"❓ *Explanation: {topic}*\n\n{response}",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Explanation sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Explain error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle any non-command messages"""
    user_message = update.message.text
    logger.info(f"💬 User message: {user_message}")
    
    msg = await update.message.reply_text(
        f"🤔 Let me help you understand: *{user_message}*",
        parse_mode='Markdown'
    )
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"""Answer this question in a clear, educational way: {user_message}

Make your response:
1. Start with a direct answer
2. Add context and explanation
3. Include an example if helpful
4. End with a summary

Keep it beginner-friendly and easy to understand."""
        
        response = get_ai_response(prompt)
        await msg.edit_text(response)
        logger.info(f"✅ Response sent")
        
    except Exception as e:
        logger.error(f"❌ Message error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

def main():
    print("=" * 60)
    print("🤖 LEARNING BOT - OpenRouter Version")
    print("=" * 60)
    print("✅ Using FREE OpenRouter models")
    print("📱 Bot: @YourBotUsername")
    print("=" * 60)
    print("\n📱 Test these commands on Telegram:")
    print("   /lesson Python")
    print("   /quiz Python")
    print("   /explain recursion")
    print("   What is AI? (ask anything!)")
    print("\nPress Ctrl+C to stop\n")
    
    # Create application
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("lesson", lesson))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("explain", explain))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    app.run_polling()

if __name__ == "__main__":
    main()
