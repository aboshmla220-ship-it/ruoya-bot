import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if "من انت" in text:
        await update.message.reply_text("أنا رؤيا، أساعدك تفهم رؤياك")
    elif text.startswith("رأيت"):
        await update.message.reply_text("رؤياك وصلتني، راح أحللها لك قريباً")
    else:
        await update.message.reply_text("ارسل لي رؤياك تبدأ بـ رأيت...")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot started...")
    app.run_polling()
