import os
from flask import Flask
from threading import Thread
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
Thread(target=run_web, daemon=True).start()
import os
import requests
import csv
import io
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SHEET_URL = "https://docs.google.com/spreadsheets/d/18-NQArRHYUSdNnEERKC5MxqWuBEBEBdg4tLuQBKuGqQ/export?format=csv"

FALLBACK_PROMPT = """
أنت رؤيا، مفسر أحلام ذكي ودود.
تكلم باللهجة السعودية البيضاء، قريب من القلب.
"""

def get_prompt():
    try:
        r = requests.get(SHEET_URL, timeout=10)
        if r.status_code == 200:
            reader = csv.reader(io.StringIO(r.text))
            rows = list(reader)
            lines = []
            for row in rows:
                if row and row[0].strip():
                    lines.append(row[0].strip())
            if lines:
                return "\n".join(lines)
    except:
        pass
    return FALLBACK_PROMPT

user_history = {}

def ask_gemini(prompt):
    models = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.0-flash-lite"]
    for model in models:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except:
            continue
    return "المعذرة، صار ضغط على الخدمة، جرب بعد دقيقة 🌙"

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("هلا فيك في رؤيا 🌙\n\nارسلي حلمك مثل ما هو، وانا بفسره لك وأسألك سؤال واحد يناسب حلمك.\n\nجرب ترسل: حلمت اني اطير فوق الرياض")

async def about_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أنا رؤيا 🌙\n\nهدفي: أفسر أحلامك بطريقة قريبة منك، مو نسخ ولصق.\nأتعلم من كلامك وأسلوبك، وكل ما كلمتني أصير أذكى معك.")

async def research_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("وضع البحث والتطور 🧠\n\nالحين أنا في وضع التدريب.\nارسلي 3-4 أحلام مختلفة، وبعد كل سؤال اسألك اياه قل لي:\nحلو سؤالك، كمل - أو - غير سؤالك، هذا مكرر\n\nكذا أتعلم وش يعجبك وأتطور.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_text = update.message.text
    history = user_history.get(user_id, "")
    SYSTEM_PROMPT = get_prompt()
    full_prompt = SYSTEM_PROMPT + f"\n\nمحادثتك السابقة مع هذا الضيف:\n{history}\n\nرسالته الجديدة: {user_text}"
    reply = ask_gemini(full_prompt)
    user_history[user_id] = (history + f"\nضيف: {user_text}\nبوت: {reply}\n")[-4000:]
    await update.message.reply_text(reply[:4000])

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("about", about_cmd))
    app.add_handler(CommandHandler("research", research_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()
