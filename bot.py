cat > bot.py << 'EOF'
import os
import logging
from dotenv import load_dotenv
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables from .env
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

if not TELEGRAM_TOKEN or not NVIDIA_API_KEY:
    raise ValueError("Missing API keys in .env file!")

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=NVIDIA_API_KEY)

logging.basicConfig(level=logging.INFO)

# ===== STUDY-ONLY SYSTEM PROMPT =====
STUDY_PROMPT = """You are a helpful study assistant.  
- ONLY answer questions related to education, learning, academics, science, history, mathematics, languages, or general knowledge.  
- If a question is NOT study-related, respond with:  
  "I'm here to help with study topics only. Please ask something educational."  
- Keep answers clear, concise, and educational.  
- Do NOT engage in political, personal, or controversial topics."""

def search_web(query):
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
    full = prompt
    if search_context:
        full = f"Based on this educational info:\n{search_context}\n\nQuestion: {prompt}"
    try:
        completion = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            messages=[
                {"role": "system", "content": STUDY_PROMPT},
                {"role": "user", "content": full}
            ],
            temperature=0.5,
            max_tokens=500,
        )
        return completion.choices[0].message.content
    except Exception as e:
        logging.error(f"NVIDIA error: {e}")
        return "I'm having trouble connecting. Please try again later."

async def start(update, context):
    await update.message.reply_text(
        "📚 *Study Assistant Bot*\n"
        "I answer only educational questions.\n\n"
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
    response = get_educational_response(f"Create 3 multiple‑choice questions about {topic} with answers and explanations.")
    await msg.edit_text(f"📝 *Quiz: {topic}*\n\n{response}", parse_mode='Markdown')

async def explain_command(update, context):
    if not context.args:
        await update.message.reply_text("Example: `/explain DNA replication`")
        return
    topic = " ".join(context.args)
    msg = await update.message.reply_text(f"🔍 Explaining *{topic}*...", parse_mode='Markdown')
    response = get_educational_response(f"Explain {topic} clearly with definition, example, and analogy.")
    await msg.edit_text(f"📖 *{topic}*\n\n{response}", parse_mode='Markdown')

async def handle_message(update, context):
    await process_question(update, update.message.text)

async def process_question(update, query):
    msg = await update.message.reply_text("🔍 Thinking...")
    search = None
    if len(query.split()) > 3:
        search = search_web(query)
    response = get_educational_response(query, search)
    await msg.edit_text(response)

def main():
    print("=" * 60)
    print("📚 STUDY BOT (NVIDIA AI) – Running")
    print("=" * 60)
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ask", ask_command))
    app.add_handler(CommandHandler("quiz", quiz_command))
    app.add_handler(CommandHandler("explain", explain_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
EOF