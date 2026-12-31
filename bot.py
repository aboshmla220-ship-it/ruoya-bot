import os, json, threading, time, requests
from flask import Flask
import telebot
from groq import Groq

TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")
SHEET_URL = os.environ.get("SHEET_CSV_URL")

bot = telebot.TeleBot(TOKEN)
client = Groq(api_key=GROQ_KEY)
app = Flask(__name__)

# ===== ملفات التعلم والتوسع =====
LEARN_FILE = "learning.json"
BACKUP_FILE = "backup.json"

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except:
        pass

learning = load_json(LEARN_FILE, {"dreams": [], "good": 0, "bad": 0, "feedbacks": []})
users = load_json("users.json", {})

def get_prompt():
    try:
        r = requests.get(SHEET_URL, timeout=10)
        lines = r.text.splitlines()
        if len(lines) >= 2:
            # العمود الثاني = Prompt
            parts = lines[1].split(",", 1)
            if len(parts) > 1 and parts[1].strip():
                return parts[1].strip().strip('"')
    except:
        pass
    return "أنت مفسر أحلام خبير، فسر الحلم بأسلوب دافئ، روحاني، ومختصر، واختم بسؤال."

def save_backup():
    while True:
        try:
            data = {"prompt": get_prompt(), "learning": learning, "time": time.time()}
            save_json(BACKUP_FILE, data)
            save_json(LEARN_FILE, learning)
        except:
            pass
        time.sleep(86400) # كل 24 ساعة نسخة احتياطية

threading.Thread(target=save_backup, daemon=True).start()

def build_context():
    # البوت يتذكر آخر 5 أحلام عشان يتطور
    last = learning["dreams"][-5:]
    if not last:
        return ""
    ctx = "\n\nأحلام سابقة تعلمت منها:\n"
    for d in last:
        ctx += f"- حلم: {d.get('dream','')[:100]} | تفسيرك كان: {d.get('reply','')[:100]}\n"
    return ctx

@bot.message_handler(commands=['start'])
def start(m):
    users[str(m.chat.id)] = m.from_user.first_name or "صديقي"
    save_json("users.json", users)
    bot.reply_to(m, "أهلاً فيك في بوت رؤيا 🌙\n\nارسل لي حلمك، وأنا أفسره لك.\n\nأوامر مهمة:\n/احلامي - تشوف أحلامك السابقة\n/تقرير - تقرير عن أحلامك\n/مساعدة - كيف تستخدم البوت")

@bot.message_handler(commands=['احلامي'])
def my_dreams(m):
    my = [d for d in learning["dreams"] if d.get("user") == str(m.chat.id)]
    if not my:
        bot.reply_to(m, "لسا ما فسرت لك أي حلم، ارسل لي حلمك الأول 🌙")
        return
    txt = "أحلامك السابقة:\n\n"
    for d in my[-5:]:
        txt += f"🌙 {d.get('dream','')[:80]}\n\n"
    bot.reply_to(m, txt)

@bot.message_handler(commands=['تقرير'])
def report(m):
    my = [d for d in learning["dreams"] if d.get("user") == str(m.chat.id)]
    total = len(my)
    bot.reply_to(m, f"📊 تقريرك:\n\nعدد أحلامك: {total}\nتقييمات ممتازة للبوت: {learning['good']}\n\nكل ما ترسل أحلام أكثر، البوت يفهمك أكثر ويتطور معك.")

@bot.message_handler(commands=['مساعدة'])
def help_cmd(m):
    bot.reply_to(m, "اكتب حلمك مثل: حلمت اني اطير فوق البحر\n\nبعد التفسير، قل لي:\n- ممتاز / صح = البوت يتعلم انه صح\n- غلط / مو صح = البوت يتعلم ويعدل نفسه")

@bot.message_handler(func=lambda m: True)
def handle(m):
    text = m.text.strip()
    low = text.lower()

    # ===== التعلم من التقييم =====
    if low in ["ممتاز", "صح", "صحيح", "حلو", "شكرا", "ممتازة"]:
        learning["good"] += 1
        learning["feedbacks"].append({"text": text, "type": "good"})
        save_json(LEARN_FILE, learning)
        bot.reply_to(m, "شكراً لك 🌙 سجلت ان تفسيري كان ممتاز، وبصير أفضل المرة الجاية.")
        return
    if low in ["غلط", "مو صح", "خطأ", "مو صحيح", "سيء"]:
        learning["bad"] += 1
        learning["feedbacks"].append({"text": text, "type": "bad"})
        save_json(LEARN_FILE, learning)
        bot.reply_to(m, "آسف، سجلت ان التفسير ما كان دقيق، وراح أعدل نفسي وأكون أدق المرة الجاية. ارسل لي الحلم مرة ثانية بتفاصيل أكثر؟")
        return

    # ===== تفسير الحلم =====
    bot.send_chat_action(m.chat.id, 'typing')
    prompt = get_prompt()
    context = build_context()
    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": prompt + context},
                {"role": "user", "content": text}
            ],
            temperature=0.7,
            max_tokens=800
        )
        reply = res.choices[0].message.content
    except Exception as e:
        reply = "صار عندي ضغط شوي، ارسل حلمك مرة ثانية 🌙"

    # حفظ الحلم للتعلم والتوسع
    learning["dreams"].append({"user": str(m.chat.id), "dream": text, "reply": reply})
    # نحتفظ بآخر 200 حلم فقط عشان ما يثقل
    learning["dreams"] = learning["dreams"][-200:]
    save_json(LEARN_FILE, learning)

    bot.reply_to(m, reply + "\n\n---\nكيف كان التفسير؟ قل: ممتاز أو غلط، عشان أتعلم منك.")

@app.route('/')
def home():
    return "Bot is running - Self Learning Mode"

def run_bot():
    while True:
        try:
            bot.infinity_polling(timeout=60)
        except:
            time.sleep(5)

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
