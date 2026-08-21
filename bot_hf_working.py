import logging
import requests
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = "8744941292:AAFrWqGJnXvtK9oExOd_BmHTKlT7B6EJkPk"

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def get_ai_response(prompt):
    """Get FREE response from Hugging Face (NO API key needed)"""
    try:
        # Using multiple free models
        models = [
            "google/flan-t5-large",
            "microsoft/DialoGPT-medium",
            "facebook/blenderbot-400M-distill"
        ]
        
        for model in models:
            try:
                url = f"https://api-inference.huggingface.co/models/{model}"
                
                response = requests.post(
                    url,
                    json={
                        "inputs": prompt,
                        "parameters": {
                            "max_length": 300,
                            "temperature": 0.7
                        }
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if isinstance(data, list) and len(data) > 0:
                        result = data[0].get('generated_text', '')
                        if result and len(result) > 10:
                            logger.info(f"✅ Response from {model}")
                            return result
                elif response.status_code == 503:
                    # Model is loading, wait
                    time.sleep(2)
                    continue
            except:
                continue
        
        return "I couldn't generate a response. Please try again."
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return f"Error: {str(e)[:100]}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎓 *Welcome to Learning Bot!*\n\n"
        "I'm powered by FREE Hugging Face AI 🤗\n\n"
        "Try these commands:\n"
        "`/lesson Python` - Get a detailed lesson\n"
        "`/quiz Python` - Take a practice quiz\n"
        "`/explain recursion` - Get a simple explanation\n\n"
        "Or just ask me anything!\n\n"
        "✨ *100% Free - No API key needed*",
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
    
    msg = await update.message.reply_text(f"📚 Creating lesson on *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"Create a comprehensive lesson about {topic}. Include introduction, key concepts, examples, and summary."
        response = get_ai_response(prompt)
        
        await msg.edit_text(
            f"📚 *Lesson: {topic}*\n\n{response}",
            parse_mode='Markdown'
        )
        logger.info(f"✅ Lesson sent: {topic}")
        
    except Exception as e:
        logger.error(f"❌ Lesson error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        
        prompt = f"Create 3 quiz questions about {topic} with multiple choice answers."
        response = get_ai_response(prompt)
        
        await msg.edit_text(
            f"📝 *Quiz: {topic}*\n\n{response}",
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
    
    msg = await update.message.reply_text(f"❓ Explaining *{topic}*...", parse_mode='Markdown')
    
    try:
        await update.message.chat.send_action(action="typing")
        
        prompt = f"Explain {topic} in simple terms with an analogy."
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
    user_message = update.message.text
    logger.info(f"💬 User message: {user_message}")
    
    msg = await update.message.reply_text(
        f"🤔 Let me help with: *{user_message}*",
        parse_mode='Markdown'
    )
    
    try:
        await update.message.chat.send_action(action="typing")
        response = get_ai_response(user_message)
        await msg.edit_text(response)
        logger.info(f"✅ Response sent")
        
    except Exception as e:
        logger.error(f"❌ Message error: {e}")
        await msg.edit_text(f"❌ Error: {str(e)[:200]}")

def main():
    print("=" * 60)
    print("🤖 LEARNING BOT - FREE Hugging Face")
    print("=" * 60)
    print("✅ 100% FREE - No API key needed!")
    print("⚡ Using multiple AI models")
    print("=" * 60)
    print("\n📱 Test these commands on Telegram:")
    print("   /lesson Python")
    print("   /quiz Python")
    print("   /explain recursion")
    print("   What is AI? (ask anything!)")
    print("\n⚠️  First response may take 5-10 seconds")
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
