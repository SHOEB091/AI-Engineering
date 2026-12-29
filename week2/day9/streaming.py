
# ============================================================
# 1. IMPORT REQUIRED LIBRARIES
# ============================================================

import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# os       -> Access environment variables.
# Path     -> Work with file and folder paths.
# dotenv   -> Load API keys from the .env file.
# Groq     -> Connect to Groq's LLM API.


# ============================================================
# 2. LOAD ENVIRONMENT VARIABLES
# ============================================================

# Load environment variables from the .env file.
load_dotenv()

# Retrieve the Groq API key.
# We don't hardcode the API key in our Python file.
my_api_key = os.getenv("GROQ_API_KEY")

# Check whether the API key exists.
# If it doesn't exist, stop program execution.
if not my_api_key:
    raise ValueError("API key kaha hai bhai")


# ============================================================
# 3. INITIALIZE GROQ CLIENT
# ============================================================

# Create a Groq client using the API key.
# This client allows us to communicate with Groq's API.
client = Groq(api_key=my_api_key)


# ============================================================
# 4. SELECT THE LLM MODEL
# ============================================================

# Select the model that will generate our response.
model = "llama-3.3-70b-versatile"


# ============================================================
# 5. DEFINE THE USER PROMPT
# ============================================================

# This is the question or instruction we want to send
# to the Large Language Model.

prompt = "Explain how internet works."


# ============================================================
# 6. CREATE A MESSAGE
# ============================================================

# Groq chat completion API expects messages in a list.
#
# Every message contains:
# role    -> Who is sending the message.
# content -> Actual message or prompt.
#
# Here, role is "user" because we are sending
# a question from the user.

message = {
    "role": "user",
    "content": prompt
}


# ============================================================
# 7. CREATE THE MESSAGES LIST
# ============================================================

# Convert the individual message into a list.
#
# Why?
# Because the chat completion API accepts
# a list of conversation messages.
#
# We can add system, user and assistant messages
# to this list when building conversational applications.

messages = [message]


# ============================================================
# 8. NORMAL RESPONSE (NON-STREAMING)
# ============================================================

# This is the traditional way of getting an LLM response.
#
# The API waits until the model generates its COMPLETE answer.
# Only after that does Python receive the response.
#
# These lines are commented out because we are using streaming
# in the current implementation.

# response1 = client.chat.completions.create(
#     model=model,
#     messages=messages
# )

# Print the complete API response object.
# print(response1)

# Extract the complete generated text.
# answer = response1.choices[0].message.content

# Display the complete answer.
# print(answer)


# ============================================================
# 9. ENABLE STREAMING
# ============================================================

# stream=True enables streaming.
#
# Instead of receiving the complete response at once,
# the API sends the generated response in smaller chunks.
#
# The variable 'stream' represents an iterable stream
# of response chunks.

stream = client.chat.completions.create(
    model=model,
    messages=messages,
    stream=True
)


# ============================================================
# 10. PROCESS EACH STREAMING CHUNK
# ============================================================

# Iterate over the incoming response chunks.
#
# Every iteration receives the next available chunk
# from the LLM.

for chunk in stream:

    # Extract the newly generated text from the chunk.
    #
    # choices[0] -> First response choice.
    # delta      -> Contains newly generated information.
    # content    -> Contains the actual text.
    #
    # Unlike non-streaming mode, we use delta.content
    # instead of message.content.

    content = chunk.choices[0].delta.content


    # ========================================================
    # 11. CHECK WHETHER THE CHUNK HAS TEXT
    # ========================================================

    # Some chunks may contain metadata or no text.
    # Therefore, check whether content exists before printing.

    if content:

        # Print the newly received text.
        #
        # end="":
        # Prevents print() from adding a newline
        # after every chunk.
        #
        # flush=True:
        # Immediately displays the output in the terminal
        # instead of waiting for the output buffer to fill.
        #
        # This creates the effect of the LLM
        # typing its answer in real time.

        print(content, end="", flush=True) # flush = true means print immediately .


# ============================================================
# END OF STREAMING IMPLEMENTATION
# ============================================================
