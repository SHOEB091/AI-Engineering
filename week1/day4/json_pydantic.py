
import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, EmailStr

# --------------------------------------------------
# STEP 1: Load environment variables
# --------------------------------------------------

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

# Initialize Groq client
client = Groq(api_key=my_api_key)


# --------------------------------------------------
# STEP 2: Define the Pydantic model
# --------------------------------------------------

# BaseModel allows Pydantic to validate our data
# Each field represents information we want to extract

class Ticket(BaseModel):
    name: str
    email: EmailStr
    issue: str


# Generate JSON schema from the Pydantic model
# This tells the LLM what structure the output should follow

schema = Ticket.model_json_schema()


# --------------------------------------------------
# STEP 3: Select the LLM model
# --------------------------------------------------

model = "qwen/qwen3.8-27b"


# --------------------------------------------------
# STEP 4: Customer ticket
# --------------------------------------------------

text = """
Hello, my name is Shoeb.
I have an iPhone which is not working at all.
My address is Delhi.
My phone number is 7668080711.
My email is abc@gmail.com.
"""


# --------------------------------------------------
# STEP 5: Create the system prompt
# --------------------------------------------------

system_prompt = f"""
You are an AI assistant responsible for extracting
information from customer support tickets.

Extract the following information based on this schema:

{schema}

Return only valid JSON.
Do not invent missing information.
"""


# --------------------------------------------------
# STEP 6: Create messages
# --------------------------------------------------

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content": text
    }
]


# --------------------------------------------------
# STEP 7: Configure JSON response format
# --------------------------------------------------

response_format = {
    "type": "json_object"
}


# --------------------------------------------------
# STEP 8: Send request to Groq
# --------------------------------------------------

response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format,
    temperature=0
)


# --------------------------------------------------
# STEP 9: Extract the LLM response
# --------------------------------------------------

result = response.choices[0].message.content

print("LLM Response:")
print(result)


# --------------------------------------------------
# STEP 10: Validate response using Pydantic
# --------------------------------------------------

# model_validate_json() converts JSON into a Pydantic object
# It also checks whether the data follows our schema

ticket = Ticket.model_validate_json(result)

print("\nValidated Ticket:")
print(ticket)

print("\nName:", ticket.name)
print("Email:", ticket.email)
print("Issue:", ticket.issue)
