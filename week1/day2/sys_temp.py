import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

client = Groq(api_key=my_api_key)
#model = "qwen/qwen3.6-27b"
model = "openai/gpt-oss-20b"
role = "user"
prompt  = "Write is integration just tell me in one line"

message_system={
    "role": "system",
    "content": "You are a My maths teacher"
}

message = {
    "role": role,
    "content": prompt
}
#temprate is passed here 
messages = [message_system, message]
#response = client.chat .completions.create(model=model, messages=messages)
response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature = 0.7,
    #max_tokens = 100
)
print(response.choices[0].message.content)