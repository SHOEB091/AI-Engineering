import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# 1. Load API key from .env file
load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

# 2. Setup client and model
client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-20b"
role = "user"

# 3. Define prompts
prompt1 = "Hi"
prompt2 = "explain time travel in one line"
prompt3 = "write a under 100 word essay on Machine learning"

# Create list of prompts
prompts = [prompt1, prompt2, prompt3]

# 4. Loop through each prompt and send request
for prompt in prompts:
    message = {
        "role": role,
        "content": prompt
    }
    messages = [message]

    # API call
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens = 50
    )

    # Print model's response
    print(response.choices[0].message.content)

    # Extract token usage object from response
    usage = response.usage

    # Formatted output (Prompt tokens + Completion tokens = Total tokens)
    print(f"Prompt : {prompt} --> your tokens: {usage.prompt_tokens} completion_tokens: {usage.completion_tokens} total tokens: {usage.total_tokens} Finish Reason: {response.choices[0].finish_reason}\n")