import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=my_api_key)

try:
    models = client.models.list()
    print("Available models for your API key:")
    for model in sorted(m.id for m in models.data):
        print(f" - {model}")
except Exception as e:
    print(f"Failed to fetch models: {e}")