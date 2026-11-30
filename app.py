import os
from flask import Flask, request
from dotenv import load_dotenv
import requests

load_dotenv()
app = Flask(__name__)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION")

# Demo only: this data is lost when the app restarts.
booking_sessions = {}


@app.get("/")
def home():
    return "WhatsApp appointment chatbot is running."


@app.get("/webhook")
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403


@app.post("/webhook")
def receive_message():
    data = request.get_json(silent=True) or {}

    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                messages = change.get("value", {}).get("messages", [])

                for message in messages:
                    if message.get("type") != "text":
                        continue

                    sender = message.get("from")
                    text = message.get("text", {}).get("body", "").strip()
                    reply = get_reply(sender, text)
                    send_whatsapp_message(sender, reply)
    except Exception as error:
        app.logger.exception("Webhook processing failed: %s", error)

    # Acknowledge the webhook event.
    return "EVENT_RECEIVED", 200


def get_reply(sender, text):
    session = booking_sessions.get(sender, {"step": "menu"})
    normalized = text.lower()

    if session["step"] == "menu":
        if normalized == "1" or "book" in normalized:
            booking_sessions[sender] = {"step": "name"}
            return "Sure! What is your name?"
        return "Welcome! Reply 1 to request an appointment."

    if session["step"] == "name":
        session["name"] = text
        session["step"] = "date"
        booking_sessions[sender] = session
        return f"Thanks, {text}. What date would you prefer?"

    if session["step"] == "date":
        session["date"] = text
        session["step"] = "time"
        booking_sessions[sender] = session
        return "What time would you prefer?"

    if session["step"] == "time":
        reply = (
            "Appointment request received:\\n"
            f"Name: {session['name']}\\n"
            f"Preferred date: {session['date']}\\n"
            f"Preferred time: {text}\\n\\n"
            "This is a demo request; no appointment has been confirmed."
        )
        booking_sessions.pop(sender, None)
        return reply

    booking_sessions.pop(sender, None)
    return "Reply 1 to start an appointment request."


def send_whatsapp_message(to, body):
    required = [WHATSAPP_TOKEN, PHONE_NUMBER_ID, GRAPH_API_VERSION]
    if not all(required):
        app.logger.error("WhatsApp API settings are missing; message not sent.")
        return

    url = (
        f"https://graph.facebook.com/{GRAPH_API_VERSION}/"
        f"{PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"body": body},
    }

    response = requests.post(url, headers=headers, json=payload, timeout=20)
    response.raise_for_status()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")))
