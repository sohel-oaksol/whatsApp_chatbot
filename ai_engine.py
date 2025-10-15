import os
import openai
from dotenv import load_dotenv
from rag_pipeline import retrieve_relevant_chunks
from database import get_recent_messages

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

async def generate_ai_reply(user_message: str, user_number: str) -> str:
    history = get_recent_messages(user_number)
    context_chunks = retrieve_relevant_chunks(user_message)
    context = "\n\n".join(context_chunks)

    messages = [
        {
            "role": "system",
            "content": f"You are a friendly and professional WhatsApp support assistant. "
                       f"Use this knowledge base to answer:\n\n{context}"
        }
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=300,
        temperature=0.6
    )

    return response.choices[0].message.content.strip()
