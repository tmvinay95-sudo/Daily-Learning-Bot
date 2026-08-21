cat > README.md << 'EOF'
# 📚 Daily Learning Bot – Telegram Study Assistant

This Telegram bot helps you learn by answering educational questions, generating quizzes, and explaining concepts – all powered by NVIDIA AI.

## Features
- ✅ Answers only study‑related questions.
- ❌ Politely refuses off‑topic questions.
- 🧠 Uses NVIDIA Llama 3.1 8B for fast, accurate responses.
- 🔍 Optional real‑time web search for up‑to‑date information.

## Commands
- `/ask What is photosynthesis?` – Get an answer.
- `/quiz History` – Take a quiz.
- `/explain Quantum Mechanics` – Get a detailed explanation.

## Setup
1. Clone this repository.
2. Copy `.env.template` to `.env` and fill in your keys.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python bot.py`

## Environment Variables
- `TELEGRAM_TOKEN` – Your Telegram bot token (from @BotFather).
- `NVIDIA_API_KEY` – Your NVIDIA API key (from build.nvidia.com).

## License
MIT – feel free to use and modify.
EOF