from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import os

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

models = client.models.list()

print("\nAVAILABLE MODELS:\n")

for model in models.data:
    if model.active:
        print(model.id)