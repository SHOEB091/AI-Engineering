import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv(""))

models = client.models.list()
for model in sorted(models.data, key=lambda x: x.id):
    print(model.id)