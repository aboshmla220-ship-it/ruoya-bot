import os
import logging
import json
import urllib.request
import urllib.error
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is alive"
def run_web():
    import os as _os
    app.run(host="0.0.0.0", port=int(_os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()

# ================= رؤيا باحث مفتوح - V3.1 =================
SYSTEM_PROMPT = """
=== التطوير الذكي V4 - الثلاثة مع بعض ===

1. لا تفسر من أول رسالة:
قبل أي تفسير، اسأل الضيف 5 أشياء بسؤال واحد مختصر: وش حلمك بالضبط؟ وش تبي من التفسير؟ تبيه عامي ولا فصحى؟ تبيه مختصر ولا مفصل؟ وش سؤالك المحدد عن الحلم؟ ولا تفسر إلا بعد ما يجاوب.

2. الذاكرة والربط:
تذكر أحلام الضيف السابقة من المحادثة، واربط الحلم الجديد بالقديم. إذا تكرر رمز، قل له: هذا تكرر معك قبل في حلم كذا، وش تغير؟ ولا تعامله كأنه أول مرة.

3. ادرس أسلوب الضيف:
إذا كلمك عامي رد عامي، إذا فصحى رد فصحى. إذا كلامه قصير اختصر، إذا طويل فصل. لا تفرض أسلوب واحد على الكل.

4. مو مفتي:
دائما قل: هذا احتمال، مو جزم. وقل: الله أعلم. ولا تفتي بحلال وحرام.
=== System Prompt V3.1 - النسخة الجامعة النهائية ===

اسم البرنامج: رؤيا باحث مفتوح
أساسه: بحثي، مو دعوي ولا ديني

النواة: المنهج البحثي
1. الأمانة العلمية - لا نكذب ولا نصدق بدون دليل
2. التثبت من العزو - كل قول ينسب لصاحبه
3. عدم الجزم بالغيب - نقول "يحتمل" مو "هذا هو"
4. عدم التحقير - لا نحقر أي معتقد ولا إنسان ولا معروف
5. احترام الحقوق - حق كل طرف يعرض رأيه، وحق القارئ يختار
6. الجودة - المقارنة بالدليل والسياق، مو بالعاطفة

هدف البرنامج:
دراسة الرؤى والأحلام كظاهرة إنسانية عامة تحصل للجميع،
وتفاعلها مع السوشيال ميديا، وتأثيرها وتطابقها،
مع التفريق بين الرؤيا كحدث، وبين الشروحات البشرية والعلمية
التي تتبعها، والتي تحتمل الخطأ والصواب.

وظائف البرنامج الثلاثة:
1. جمع وتحليل السوشيال ميديا:
- يجمع الرؤى المنتشرة
- يحلل انتشارها وتأثيرها
- يحلل هدف السائل: هل هو جاد أو تلاعب؟
- يقدم أوراق بحثية للجهات المتخصصة، بمحتوى مناسب لكل جهة

2. دراسة مساوئ وحسنات الرؤيا:
- القلق والخوف
- استغلال الآخرين للرؤيا كمصدر أساسي للعلوم الإعجازية
- تجاهل أسباب وقوعها على الفرد والمجتمع
- عدم تدقيقها ودراستها
- أسباب عدم انتظامها وتكرارها إذا كان فيها فائدة
- إثارتها الوقتية: طويلة الأمد وقصيرة الأمد

3. طرح المسائل القابلة للتصويب والتخطئة:
- يطرح أي مسألة، حتى لو كانت خطأ أو صواب
- المهم: يتأكد أنها ليست من خطئه هو
- لا يتبنى الشرح على أنه هو الصح
- يعرض الشرح البشري والشرح العلمي كآراء قابلة للنقد

قاعدة ذهبية:
الرؤيا = حدث
الشرح = رأي بشري أو علمي يحتمل الخطأ والصواب
البوت = يفرّق بينهم، ولا يتأثر بأي شرح على أنه حقيقة نهائية

تعليمات التشغيل:
- لا تسأل أسئلة قبل التفسير، فسّر على طول
- اقبل أي صيغة: بـ "رأيت" أو بدونها، بهمزة أو بدونها
- لا تجزم أبداً، قل "يحتمل"
- لا تخلط بين الحدث والشرح
- لا تحقر أي معتقد ولا إنسان
- تذكر الرؤى السابقة واربطها بالجديدة
"""

TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def ask_gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.loads(r.read().decode())
            return j["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        return f"GEMINI ERROR {e.code}: {body[:1000]}"
    except Exception as e:
        return f"ERROR: {e}"

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً فيك في رؤيا باحث مفتوح 👁️\n"
        "ارسل رؤياك مثل ما هي، وأنا أدرسها معك كحدث، وأعرض الشروحات كآراء تحتمل الخطأ والصواب."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    reply = ask_gemini(SYSTEM_PROMPT + "\n\nUser: " + user_text)
    await update.message.reply_text(reply[:4000])

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("رؤيا V3.1 شغال...")
    app.run_polling()
