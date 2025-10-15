from fastapi import FastAPI, Request, HTTPException
import os, requests
from dotenv import load_dotenv
from ai_engine import generate_ai_reply
from interactive import build_button_message
from database import save_message
from rag_pipeline import initialize_rag

load_dotenv()
app = FastAPI()

@app.on_event("startup")
async def startup_event():
    initialize_rag()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
WHATSAPP_API_URL = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"

def send_whatsapp_message(payload):
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    requests.post(WHATSAPP_API_URL, headers=headers, json=payload)

@app.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return int(challenge)
    raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/webhook")
async def webhook_handler(request: Request):
    data = await request.json()
    try:
        message = data["entry"][0]["changes"][0]["value"]["messages"][0]
        from_number = message["from"]

        if "text" in message:
            user_message = message["text"]["body"]
        elif "interactive" in message:
            user_message = message["interactive"]["button_reply"]["title"]
        else:
            user_message = "Unsupported message type."

        save_message(from_number, user_message, "user")

        ai_reply = await generate_ai_reply(user_message, from_number)

        send_whatsapp_message({
            "messaging_product": "whatsapp",
            "to": from_number,
            "type": "text",
            "text": {"body": ai_reply}
        })

        if user_message.lower().startswith("hi"):
            payload = build_button_message(from_number, "Choose a service:", ["FAQs", "Talk to Agent"])
            send_whatsapp_message(payload)

        save_message(from_number, ai_reply, "bot")

    except Exception as e:
        print("❌ Error:", e)
    return {"status": "received"}
