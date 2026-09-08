import os
from dotenv import load_dotenv
from groq import Groq

# 1. Load environment variables from the .env file
load_dotenv()

# Retrieve API key from environment variables
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

# 2. Initialize the Groq client
client = Groq(api_key=my_api_key)

# Specify the model (e.g., 'llama-3.3-70b-versatile', 'llama-3.1-8b-instant')
# Replace with your intended model identifier if using a custom endpoint
model = "openai/gpt-oss-20b"
role = "user"

# 3. Define the list of prompts to send
prompts = [
    "Hi",
    "explain time travel in one line",
    "write a short poem about the beauty of nature."
]

# Track cumulative token usage across all queries
overall_prompt_tokens = 0
overall_completion_tokens = 0
overall_total_tokens = 0

print("--- Starting Batch API Calls ---\n")

# 4. Iterate over each prompt in the list
for index, prompt_text in enumerate(prompts, start=1):
    # Construct the message payload expected by the Groq chat completion API
    messages = [
        {
            "role": role,
            "content": prompt_text
        }
    ]

    # Make the API call to generate a completion
    response = client.chat.completions.create(
        model=model,
        messages=messages
    )

    # Extract the generated message text
    reply_content = response.choices[0].message.content

    # Extract token usage metadata from the response object
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    total_tokens = response.usage.total_tokens

    # Accumulate running totals
    overall_prompt_tokens += prompt_tokens
    overall_completion_tokens += completion_tokens
    overall_total_tokens += total_tokens

    # Display results for this specific prompt
    print(f"[{index}] Prompt: \"{prompt_text}\"")
    print(f"Response:\n{reply_content}\n")
    print(f"Tokens Used -> Prompt: {prompt_tokens} | Completion: {completion_tokens} | Total: {total_tokens}")
    print("-" * 60)

# 5. Display grand total summary
print("\n--- Summary of All Calls ---")
print(f"Total Prompt Tokens:     {overall_prompt_tokens}")
print(f"Total Completion Tokens: {overall_completion_tokens}")
print(f"Total Combined Tokens:   {overall_total_tokens}")