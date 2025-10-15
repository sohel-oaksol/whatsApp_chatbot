import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB")

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]
chat_collection = db["chats"]

def save_message(user, message, sender):
    chat_collection.insert_one({
        "user": user,
        "message": message,
        "sender": sender,
        "timestamp": datetime.utcnow()
    })

def get_recent_messages(user, limit=5):
    cursor = chat_collection.find({"user": user}).sort("timestamp", -1).limit(limit)
    messages = list(cursor)[::-1]
    return [{"role": "user" if m["sender"] == "user" else "assistant", "content": m["message"]} for m in messages]
