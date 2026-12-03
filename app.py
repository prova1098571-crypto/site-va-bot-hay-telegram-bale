import requests
import time
import threading
from flask import Flask, render_template_string, request, jsonify

# ==========================================================
# 🔴 تنظیمات (توکن‌ها و کلیدها)
# ==========================================================
TELEGRAM_TOKEN = "9006410743:AAHUemxADVY1tNnY0YSj_SSROR9-mH30j_c"
BALE_TOKEN = "330053742:iBs8FSaAw7bScV6cynmdCnNrDKGmy-i1ci0"
GROQ_API_KEY = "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"

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# ==========================================================
# 🧠 مغز مشترک هوش مصنوعی (برای همه)
# ==========================================================
user_histories = {}

def get_ai_response(user_id, text):
    if user_id not in user_histories:
        user_histories[user_id] = [
            {"role": "system", "content": "تو یک دستیار هوشمند، مهندس، مهربان و خودمانی هستی. جواب‌ها رو فارسی، دقیق و دوستانه بده."}
        ]
    
    user_histories[user_id].append({"role": "user", "content": text})
    messages = user_histories[user_id][-10:]
    
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": "openai/gpt-oss-120b", "messages": messages, "temperature": 0.7}
    
    try:
        response = requests.post(GROQ_URL, headers=headers, json=payload)
        result = response.json()
        ai_text = result['choices'][0]['message']['content']
        user_histories[user_id].append({"role": "assistant", "content": ai_text})
        return ai_text
    except Exception as e:
        print(f"خطای API: {e}")
        return "مهندس جان، الان یه مشکل فنی دارم. دوباره امتحان کن."

# ==========================================================
# 📱 ۱. بخش ربات تلگرام
# ==========================================================
def run_telegram_bot():
    print("🤖 ربات تلگرام روشن شد...")
    offset = 0
    while True:
        try:
            url = f"{TELEGRAM_API}/getUpdates?offset={offset}&timeout=30"
            response = requests.get(url).json()
            if response.get("ok") and "result" in response:
                for update in response["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update and "text" in update["message"]:
                        msg = update["message"]
                        chat_id = msg["chat"]["id"]
                        user_id = msg["from"]["id"]
                        text = msg["text"]
                        
                        if text == "/start":
                            requests.post(f"{TELEGRAM_API}/sendMessage", json={"chat_id": chat_id, "text": "سلام! من دستیار هوش مصنوعی هستم. هر سوالی داری بپرس. 🌟"})
                            continue
                        
                        requests.post(f"{TELEGRAM_API}/sendChatAction", json={"chat_id": chat_id, "action": "typing"})
                        ai_reply = get_ai_response(f"TG_{user_id}", text)
                        requests.post(f"{TELEGRAM_API}/sendMessage", json={"chat_id": chat_id, "text": ai_reply})
        except Exception as e:
            print(f"خطای تلگرام: {e}")
            time.sleep(3)

# ==========================================================
# 🟢 ۲. بخش ربات بله
# ==========================================================
def run_bale_bot():
    print("🤖 ربات بله روشن شد...")
    offset = 0
    while True:
        try:
            url = f"{BALE_API}/getUpdates?offset={offset}&timeout=30"
            response = requests.get(url).json()
            if "result" in response:
                for update in response["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update and "text" in update["message"]:
                        msg = update["message"]
                        chat_id = msg["chat"]["id"]
                        user_id = msg["from"]["id"]
                        text = msg["text"]
                        first_name = msg["from"].get("first_name", "کاربر")
                        
                        if text == "/start":
                            welcome = f"سلام {first_name} عزیز 🌟\nبه ربات هوش مصنوعی **بله مهندس** خوش آمدی!"
                            requests.post(f"{BALE_API}/sendMessage", json={"chat_id": chat_id, "text": welcome})
                            continue
                        
                        requests.post(f"{BALE_API}/sendMessage", json={"chat_id": chat_id, "text": "در حال فکر کردن... 🤔"})
                        ai_reply = get_ai_response(f"BL_{user_id}", text)
                        requests.post(f"{BALE_API}/sendMessage", json={"chat_id": chat_id, "text": ai_reply})
        except Exception as e:
            print(f"خطای بله: {e}")
            time.sleep(3)

# ==========================================================
# 🌐 ۳. بخش وب‌سایت (Flask)
# ==========================================================
app = Flask(__name__)
app.secret_key = "saria_ai_secret_123"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>هوش مصنوعی ساریا</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
        body { font-family: 'Vazirmatn', Tahoma, sans-serif; background: linear-gradient(135deg, #1e130c, #9a8478); color: #fff; height: 100vh; display: flex; justify-content: center; align-items: center; margin: 0; }
        .chat-container { background: rgba(255, 255, 255, 0.1); backdrop-filter: blur(10px); border-radius: 20px; width: 90%; max-width: 600px; height: 80vh; display: flex; flex-direction: column; border: 1px solid rgba(255,255,255,0.2); }
        .header { background: rgba(0,0,0,0.3); padding: 15px; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.1); }
        .header h1 { margin: 0; font-size: 18px; color: #ffb347; }
        .chat-box { flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 15px; }
        .message { max-width: 80%; padding: 12px 18px; border-radius: 15px; line-height: 1.6; font-size: 14px; }
        .user-msg { background: linear-gradient(45deg, #ff7e5f, #feb47b); align-self: flex-start; }
        .ai-msg { background: rgba(0,0,0,0.4); align-self: flex-end; border: 1px solid rgba(255,255,255,0.1); }
        .input-area { display: flex; padding: 15px; background: rgba(0,0,0,0.3); gap: 10px; }
        .input-area input { flex: 1; padding: 12px; border-radius: 10px; border: none; background: rgba(255,255,255,0.2); color: #fff; font-family: inherit; outline: none; }
        .input-area button { padding: 12px 25px; border-radius: 10px; border: none; background: linear-gradient(45deg, #11998e, #38ef7d); color: #fff; font-weight: bold; cursor: pointer; }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="header"><h1>🤖 دستیار هوشمند ساریا</h1></div>
        <div class="chat-box" id="chat-box">
            <div class="message ai-msg">سلام مهندس! من دستیار هوشمند تو هستم. هر چی دوست داری بپرس. 🌿</div>
        </div>
        <div class="input-area">
            <input type="text" id="user-input" placeholder="پیامت رو بنویس..." onkeypress="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()">ارسال</button>
        </div>
    </div>
    <script>
        const chatBox = document.getElementById('chat-box');
        const userInput = document.getElementById('user-input');
        
        function addMessage(text, type) {
            const div = document.createElement('div');
            div.className = `message ${type === 'user' ? 'user-msg' : 'ai-msg'}`;
            div.innerText = text;
            chatBox.appendChild(div);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
        
        async function sendMessage() {
            const text = userInput.value.trim();
            if (!text) return;
            addMessage(text, 'user');
            userInput.value = '';
            
            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text })
                });
                const data = await res.json();
                addMessage(data.reply, 'ai');
            } catch (e) {
                addMessage("ارتباط با سرور برقرار نشد.", 'ai');
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def web_chat():
    data = request.json
    text = data.get("message")
    # استفاده از یک ID ثابت برای وب (چون سیستم لاگین نداریم)
    reply = get_ai_response("WEB_USER", text)
    return jsonify({"reply": reply})

# ==========================================================
# 🚀 اجرای همه با هم
# ==========================================================
if __name__ == "__main__":
    # ۱. روشن کردن ربات‌ها در پس‌زمینه
    threading.Thread(target=run_telegram_bot, daemon=True).start()
    threading.Thread(target=run_bale_bot, daemon=True).start()
    
    # ۲. روشن کردن وب‌سایت (که همزمان برای Render هم کار می‌کنه)
    print("🌐 سایت هوش مصنوعی روشن شد...")
    app.run(host='0.0.0.0', port=10000)