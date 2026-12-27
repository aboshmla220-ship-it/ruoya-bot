from flask import Flask
import threading
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is alive"
def run_web():
    import os as _os
    app.run(host="0.0.0.0", port=int(_os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()
import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler
from openai import OpenAI

# ================= رؤيا باحث مفتوح - V3.1 =================

SYSTEM_PROMPT = """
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
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً فيك في رؤيا باحث مفتوح 👁️\n"
        "ارسل رؤياك مثل ما هي، وأنا أدرسها معك كحدث، وأعرض الشروحات كآراء تحتمل الخطأ والصواب."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            temperature=0.7
        )
        await update.message.reply_text(resp.choices[0].message.content)
    except Exception as e:
        logging.error(e)
        await update.message.reply_text("صار خطأ، ارسل الرؤيا مرة ثانية.")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("رؤيا V3.1 شغال...")
    app.run_polling()
