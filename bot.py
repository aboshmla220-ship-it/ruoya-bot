import os
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")

# ذاكرة بسيطة: يتذكر رؤياك السابقة
memory = {}

def interpret(dream, user_id):
    dream = dream.lower()
    past = memory.get(user_id, [])
    past.append(dream)
    memory[user_id] = past[-5:]

    # تفسير الرموز الأساسية
    if "اطير" in dream or "طيران" in dream or "اطير" in dream:
        meaning = "الطيران في الرؤيا يدل على طموح وارتفاع، وإنك تبي تتحرر من ضغط أو قيد في حياتك."
    elif "بحر" in dream or "ماء" in dream:
        meaning = "البحر يدل على الحياة ومشاعرها، إذا كان هادي فهو راحة، وإذا كان هايج فهو ضغط تمر فيه."
    elif "سقوط" in dream or "اطيح" in dream:
        meaning = "السقوط يدل على خوف من فقدان السيطرة أو من قرار خايف تاخذه."
    elif "موت" in dream or "ميت" in dream:
        meaning = "الموت في الرؤيا غالباً ما يعني نهاية مرحلة وبداية مرحلة جديدة، مو موت حقيقي."
    elif "زواج" in dream or "عرس" in dream:
        meaning = "الزواج في الرؤيا يدل على بداية ارتباط جديد، ممكن شغل أو علاقة أو مرحلة جديدة في حياتك."
    elif "ثعبان" in dream or "حية" in dream:
        meaning = "الثعبان يدل على عدو أو خوف مخفي، أو شخص يحسدك، انتبه لمن حولك."
    else:
        meaning = "رؤياك فيها رسالة عن وضعك الحالي، حاول تتذكر شعورك فيها، لأن الشعور هو مفتاح التفسير."

    extra = ""
    if len(past) > 1:
        extra = f"\n\nلاحظت إن هذه رؤياك رقم {len(past)} عندي، ورؤياك قاعدة تتكرر فيها نفس المشاعر، وهذا يعني إن عقلك قاعد يحاول ينبهك لشي مهم."

    return f"رؤياك: {dream}\n\nتفسيرها:\n{meaning}{extra}\n\nإذا تبي تفصيل أكثر، ارسل لي وش كان شعورك في الرؤيا."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أنا رؤيا، ارسل لي أي رؤيا وأنا أفسرها لك على طول.")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    user_id = update.effective_user.id
    if text in ["من انت", "من أنت", "مين انت"]:
        await update.message.reply_text("أنا رؤيا، أدرس رؤياك وأساعدك تفهمها، وكل رؤيا ترسلها أتذكرها وأربطها باللي قبلها.")
        return
    result = interpret(text, user_id)
    await update.message.reply_text(result)

def run_web():
    port = int(os.environ.get("PORT", 10000))
    class H(BaseHTTPRequestHandler):
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", port), H).serve_forever()

if __name__ == "__main__":
    asyncio.set_event_loop(asyncio.new_event_loop())
    threading.Thread(target=run_web, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    app.run_polling()
