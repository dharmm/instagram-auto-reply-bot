from flask import Flask, request
import requests
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

app = Flask(__name__)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

# HOME ROUTE (Fix 404 issue)
@app.route("/")
def home():
    return "Instagram Bot is Running 🚀"

# WEBHOOK VERIFY (Meta verification)
@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403

# RECEIVE MESSAGE
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json

    try:
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                sender_id = messaging_event["sender"]["id"]

                if "message" in messaging_event:
                    message_text = messaging_event["message"].get("text", "")

                    if message_text:
                        reply = generate_reply(message_text)
                        send_message(sender_id, reply)

    except Exception as e:
        print("Error:", e)

    return "ok", 200

# AUTO + AI REPLY LOGIC
def generate_reply(user_msg):
    msg = user_msg.lower()

    # Business Replies
    if "hi" in msg or "hello" in msg:
        return "Hey 👋 Thanks for reaching out! How can I help you?"

    elif "price" in msg:
        return "💰 Our editing starts from ₹499. Want full details?"

    elif "portfolio" in msg:
        return "🎬 Check our work: https://yourportfolio.com"

    elif "video" in msg or "edit" in msg:
        return "🔥 We create reels, cinematic edits & YouTube videos. Want sample?"

    # 🤖 AI fallback (optional)
    try:
        if OPENAI_API_KEY:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": user_msg}]
            )
            return response.choices[0].message.content
    except Exception as e:
        print("OpenAI Error:", e)

    return "Thanks for your message! We'll get back to you soon 🙌"

# SEND MESSAGE FUNCTION
def send_message(recipient_id, text):
    url = "https://graph.facebook.com/v19.0/me/messages"

    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }

    params = {
        "access_token": PAGE_ACCESS_TOKEN
    }

    try:
        response = requests.post(url, params=params, json=payload)
        print("Message sent:", response.status_code, response.text)
    except Exception as e:
        print("Send Error:", e)

# RENDER PORT FIX
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)