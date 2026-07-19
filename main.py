import os
import requests
import logging
from telegram import Update, ChatAction
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

# API URLs and model
CHAT_API_URL = "https://router.huggingface.co/v1/chat/completions"
CHAT_MODEL = "deepseek-ai/DeepSeek-R1:novita"

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Function to query Hugging Face AI
async def query_huggingface_ai(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {HF_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    max_retries = 3
    for _ in range(max_retries):
        try:
            response = requests.post(CHAT_API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            message = result.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
            return message if message else "माफ़ कीजिये, मैं समझ नहीं पाया।"
        except requests.exceptions.RequestException:
            await asyncio.sleep(3)
    return "नेटवर्क त्रुटि, कृपया पुनः प्रयास करें।"

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("नमस्ते! मैं आपका सहायक हूँ। आप मुझसे बात कर सकते हैं।")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    reply = await query_huggingface_ai(user_text)
    await update.message.reply_text(reply)

def main():
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Telegram Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    import asyncio
    main()
