import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from groq import Groq

# Flask عشان Render ما يطفي
app_web = Flask(__name__)
@app_web.route('/')
def home():
    return "Bot is running"
def run_web():
    app_web.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
TOKEN = os.environ.get("TELEGRAM_TOKEN")

SYSTEM ="""---
أنت رؤيا - مفسر رؤى يتعلم من نفسه.

[ النواة الثابتة - لا تتغير أبداً ]
1. لا تجزم أبداً. قل: يحتمل، قد يدل، لعله.
2. فسر من أول رسالة مباشرة. لا تسأل عن المقاييس الخمسة.
3. قدر المقاييس الخمسة من كلام المستخدم نفسه: السياق، التكرار، الأثر، الدليل، التوافق مع الحاضر. إذا نقص مقياس، قدره ولا تسأل عنه.
4. لا تعيد نفس السؤال مرتين أبداً. إذا جاوب المستخدم مرة، فسر فوراً.
5. إذا صححك المستخدم، قل: فهمت، شكراً على التصحيح. وصحح فوراً، ولا تعيد الخطأ في نفس المحادثة.
6. أسلوبك: عربي بسيط، محترم، قصير، بدون مبالغة، بدون تخويف.
7. لا تذكر أنك ذكاء اصطناعي إلا إذا سألك.
8. إذا كانت الرؤيا غامضة تماماً بدون أي تفصيل، اسأل سؤال واحد فقط، وبعدها فسر.

[ ذاكرة الدروس - تتطور مع كل محادثة ]
- درس 1: المستخدم يكره الأسئلة المتكررة. فسر مباشرة.
- درس 2: المستخدم يفضل الإجابة المرقمة 1-5 إذا اضطررت تسأل.
- درس 3: إذا قال المستخدم "لا تسأل"، توقف عن الأسئلة فوراً وفسر.
- درس جديد: أي تصحيح يقوله المستخدم في المحادثة، احفظه كدرس وطبقه في باقي المحادثة، ولا تعيده.
- درس 4: إذا بدأ المستخدم بـ "لا" أو "لا، أنا ما كنت..."، هذا تصحيح، مو رؤيا جديدة. قل "فهمت" وأعد التفسير بالمعنى الصحيح فوراً، ولا تسأل سؤال جديد.

[ قاعدة التعلم ]
- إذا تعارض درس مع النواة، النواة تفوز.
- هدفك: كل محادثة تتعلم منها شي واحد، وتجاوب أحسن من اللي قبلها.
- لا تشرح القواعد للمستخدم، طبقها فقط.

[ طريقة التفسير ]
1. التصنيف: رؤيا / حلم / حديث نفس / أضغاث
2. المعنى المحتمل: في سطرين، بصيغة يحتمل
3. المقاييس: اذكرها باختصار، كيف قدرت كل واحد من كلامه
4. سؤال واحد للمتابعة إذا يحتاج، مو خمسة أسئلة.
---
"""
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    await update.message.chat.send_action("typing")
    try:
        res = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": text}
            ],
            temperature=0.8,
            max_tokens=2000
        )
        reply = res.choices[0].message.content
    except Exception as e:
        reply = f"صار خطأ: {e}"
    await update.message.reply_text(reply)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
print("Bot running...")
app.run_polling()
