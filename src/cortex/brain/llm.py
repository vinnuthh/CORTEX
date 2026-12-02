
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError(
        "GROQ_API_KEY was not found. Check your .env file."
    )

client = Groq(api_key=api_key)


def ask_cortex(prompt: str, history=None) -> str:

    messages = [
        {
            "role": "system",
            "content": (
                "You are CORTEX, a helpful AI assistant. "
                "Use the conversation history to understand "
                "follow-up questions. Do not invent personal facts."
            )
        }
    ]

    if history:
        for message in history:
            if message["role"] in ("user", "assistant"):
                messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        temperature=0.7,
        max_completion_tokens=500,
    )

    return response.choices[0].message.content
