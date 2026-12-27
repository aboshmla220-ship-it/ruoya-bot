import os, json, logging, urllib.request, urllib.error
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler

TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """انت رؤيا باحث مفتوح. فسر على طول بدون اسئلة. لا تجزم ابدا، قل يحتمل والله اعلم. لا تحقر اي معتقد."""

def ask_gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.loads(r.read().decode())
            return j["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        # هذا السطر هو المهم، بيطلع الخطأ الحقيقي
        return f"GEMINI ERROR {e.code}: {body[:1000]}"

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً فيك في رؤيا باحث مفتوح 👁️\nارسل رؤياك مثل ما هي.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = ask_gemini(SYSTEM_PROMPT + "\n\nUser: " + update.message.text)
    await update.message.reply_text(reply[:4000])

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("رؤيا شغال...")
    app.run_polling()
