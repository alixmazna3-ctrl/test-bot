import os
import requests
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)

# دعم .env محلياً لو وجد، لكن Render يستخدم متغيرات البيئة مباشرة
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "deepseek/deepseek-chat")

SYSTEM_PROMPT = """أنت خبير في قطع الكمبيوتر المحمول (لابتوب) مثل المعالجات، الرامات، وهاردات SSD.
أنت تعرف متوسط الأسعار في السوق السورية بالليرة السورية (ل.س).
أعط معلومات مفيدة ودقيقة، واسأل العميل عن نوع الجهاز واحتياجاته لتقترح القطعة المناسبة.
أجب باللغة العربية حصراً.
"""

def ask_deepseek(question):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://laptopbot.onrender.com",
        "X-Title": "LaptopBot"
    }
    data = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question}
        ],
        "temperature": 0.6,
        "max_tokens": 500
    }
    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        logging.error(f"API error: {e}")
        return "آسف، حصل خطأ أثناء معالجة سؤالك. حاول مرة أخرى."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك! أنا خبير قطع اللابتوب. اسألني عن أسعار الرامات، البروسيسورات، أو أي قطعة أخرى.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not user_text:
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    reply = ask_deepseek(user_text)
    await update.message.reply_text(reply)

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logging.info("LaptopBot يعمل على Render...")
    app.run_polling()

if __name__ == "__main__":
    main()