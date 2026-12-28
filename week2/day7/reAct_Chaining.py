
# ============================================================
# 1. IMPORT REQUIRED LIBRARIES
# ============================================================

import os
from pathlib import Path
from time import sleep
from dotenv import load_dotenv
from groq import Groq
import re


# os       -> Access environment variables.
# Path     -> Work with file and folder paths.
# sleep    -> Pause execution for a few seconds.
# dotenv   -> Load API keys from the .env file.
# Groq     -> Connect to Groq's LLM API.
# re       -> Use regular expressions to extract tool actions.


# ============================================================
# 2. LOAD ENVIRONMENT VARIABLES
# ============================================================

# Load variables stored inside the .env file.
load_dotenv()

# Retrieve the Groq API key from environment variables.
# This avoids hardcoding the API key in the Python script.
my_api_key = os.getenv("GROQ_API_KEY")

# Check whether the API key exists.
# If not, stop execution and display an error.
if not my_api_key:
    raise ValueError("API key kaha hai bhai")


# ============================================================
# 3. INITIALIZE GROQ CLIENT AND MODEL
# ============================================================

# Create a Groq client using the API key.
# This client will communicate with the Groq API.
client = Groq(api_key=my_api_key)

# Select the LLM model that will power our AI agent.
model = "llama-3.3-70b-versatile"


# ============================================================
# 4. CREATE CUSTOM TOOLS
# ============================================================

# TOOL 1: PRODUCT PRICE LOOKUP

def get_product_price(product):

    # Check which product the user is asking about.

    if product == 'iPhone 17':

        # Return the predefined price of iPhone 17.
        return 1000

    elif product == "iPhone 15":

        # Return the predefined price of iPhone 15.
        return 500

    else:

        # Return 0 if the requested product is unavailable.
        return 0


# TOOL 2: CALCULATOR

def calculator(expression):

    try:

        # Evaluate the mathematical expression.
        # Example: "5000 - 1000" returns 4000.
        return eval(expression)

    except:

        # If calculation fails, return an error message.
        return "calc error!"


# ============================================================
# 5. REGISTER AVAILABLE TOOLS
# ============================================================

# Create a dictionary containing all available tools.
#
# Dictionary structure:
# {
#     "tool_name": function_reference
# }
#
# The AI agent will select a tool by its name.
# Python will execute the corresponding function.

tools = {

    "get_product_price": get_product_price,

    "calculator": calculator

}


# ============================================================
# 6. DEFINE THE SYSTEM PROMPT
# ============================================================

# System prompt defines the AI agent's behaviour.
# It tells the LLM which tools are available
# and how to use them.

system_prompt = """

You are a shopping assistant.

You have these tools:

get_product_price(product)
calculator(expression)

IMPORTANT:
Call tools exactly like these examples:

Action: get_product_price("iPhone 17")
Action: calculator("5000 - 1000")

Never write:
get_product_price(product="iPhone 17")

Never write:
calculator(expression="5000 - 1000")

Follow these rules:

1. Decide what you need to do next.
2. Call ONLY ONE tool at a time.
3. After writing an Action, STOP immediately.
4. Never guess or invent a tool result.
5. Wait until you receive an Observation.
6. Then decide your next action.
7. When the task is complete, give the Final Answer.

Format:

Thought: what you need to do
Action: tool_name(argument)

When finished:

Final Answer: your answer

"""


# ============================================================
# 7. BUILD THE AI AGENT
# ============================================================

def run_agent(question):

    # Create conversation history.
    #
    # System message -> Defines agent instructions.
    # User message   -> Contains the user's question.
    #
    # Messages are maintained so the LLM remembers
    # previous actions and observations.

    messages = [

        {
            "role": "system",
            "content": system_prompt
        },

        {
            "role": "user",
            "content": question
        }

    ]


    # ========================================================
    # 8. AGENT EXECUTION LOOP
    # ========================================================

    # Allow the agent to perform a maximum of 5 iterations.
    #
    # Every iteration:
    # 1. Ask the LLM what to do.
    # 2. Extract its response.
    # 3. Execute a tool if requested.
    # 4. Return the tool result to the LLM.

    for step in range(5):

        print("\n------------------")

        # Display the current iteration number.
        print("STEP", step + 1)

        print("------------------")


        # ====================================================
        # 9. SEND REQUEST TO GROQ
        # ====================================================

        # Send the complete conversation history to Groq.
        # The LLM uses this context to decide the next action.

        response = client.chat.completions.create(

            # Use the selected LLM model.
            model=model,

            # Send system instructions and conversation history.
            messages=messages,

            # Temperature 0 makes responses more deterministic.
            temperature=0

        )


        # Extract the text generated by the LLM.
        answer = response.choices[0].message.content

        # Display the LLM's response in the terminal.
        print(answer)


        # ====================================================
        # 10. CHECK WHETHER THE AGENT HAS FINISHED
        # ====================================================

        # If the response contains "Final Answer:",
        # the agent has completed the task.

        if "Final Answer:" in answer:

            # Stop the execution loop.
            break


        # ====================================================
        # 11. EXTRACT THE TOOL ACTION
        # ====================================================

        # Regular expression searches for an action
        # in the LLM response.
        #
        # Example:
        # Action: get_product_price("iPhone 17")
        #
        # Group 1 -> get_product_price
        # Group 2 -> "iPhone 17"

        match = re.search(

            r"Action:\s*(\w+)\((.*?)\)",

            answer

        )


        # Check whether the LLM requested a tool.
        if match:

            # Extract the tool/function name.
            tool_name = match.group(1)

            # Extract the argument passed to the tool.
            tool_input = match.group(2)

            # Remove unnecessary spaces.
            tool_input = tool_input.strip()

            # Remove surrounding double quotes.
            # Example: "iPhone 17" becomes iPhone 17.
            tool_input = tool_input.strip('"')


            # =================================================
            # 12. EXECUTE THE SELECTED TOOL
            # =================================================

            # Check whether the requested tool exists
            # in our registered tools dictionary.

            if tool_name in tools:

                # Retrieve the corresponding Python function.
                tool = tools[tool_name]

                # Execute the function with the extracted input.
                #
                # Example:
                # get_product_price("iPhone 17")
                #
                # Returns:
                # 1000

                observation = tool(tool_input)

            else:

                # If the requested tool doesn't exist,
                # return an appropriate error.
                observation = "Tool not found"


            # =================================================
            # 13. DISPLAY TOOL RESULT
            # =================================================

            # Observation means the actual result returned
            # by the executed Python tool.

            print(
                "Observation:",
                observation
            )


            # =================================================
            # 14. UPDATE CONVERSATION HISTORY
            # =================================================

            # Add the previous LLM response to conversation history.
            #
            # This allows the LLM to remember which tool
            # it requested and why.

            messages.append({

                "role": "assistant",

                "content": answer

            })


            # =================================================
            # 15. SEND OBSERVATION BACK TO THE LLM
            # =================================================

            # Send the actual tool result back to the LLM.
            #
            # The LLM can now use this information
            # to decide its next action.

            messages.append({

                "role": "user",

                "content":

                    "Observation: "

                    + str(observation)

            })


            # Pause execution for 5 seconds.
            # This is optional and not required for the agent logic.

            sleep(5)


# ============================================================
# 16. PROVIDE USER QUESTION
# ============================================================

# Define the shopping question that the agent must solve.

prompt = """

I have 5000 rupees.

What is the price of an iphone 17?

And how much money will I have left?

"""


# ============================================================
# 17. START THE AI AGENT
# ============================================================

# Pass the user's question to the run_agent() function.
# This starts the complete Thought-Action-Observation loop.

run_agent(prompt)
