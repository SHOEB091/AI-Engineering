# JSON & Pydantic — Easy Revision Notes for 

Customer Support Ticket
Raw text provided by the customer
        |
Pydantic BaseModel
Defines the expected data structure
        |
JSON Schema
Converts the model into instructions for the LLM
        |
Groq LLM
Extracts information and returns JSON
        |
Pydantic Validation
Checks whether the returned JSON matches the model


AI Engineering

A simple, beginner-friendly guide to **JSON** and **Pydantic**—two essential tools you will use every day when building AI apps, working with LLM APIs, and getting structured outputs from AI models.

---

## 1. Quick Big Picture

- **JSON** = A universal text format to **store and send data** (looks just like a Python dictionary).
- **Pydantic** = A Python library that **checks, cleans, and validates** that data so your code doesn't crash when data is missing or has the wrong type.
- **Together in AI:** LLMs talk in text. We ask LLMs to reply in **JSON**, and we use **Pydantic** to make sure the AI's reply matches the exact structure our app expects.

---

## 2. Part 1: JSON (JavaScript Object Notation)

### What is JSON?
Think of JSON as a **universal language for data**. Whether your app is written in Python, JavaScript, Go, or Java, every language understands JSON. It stores data in **key-value pairs** (just like a Python `dict`).

### Example of JSON
```json
{
  "name": "Alex",
  "age": 24,
  "is_student": true,
  "skills": ["Python", "AI", "SQL"],
  "address": {
    "city": "Mumbai",
    "pin": 400001
  },
  "graduated_year": null
}
```

### JSON Data Types vs Python
| JSON Type | Example | Python Equivalent |
| :--- | :--- | :--- |
| **String** | `"hello"` *(must use double quotes)* | `str` |
| **Number** | `42`, `3.14` | `int`, `float` |
| **Boolean** | `true`, `false` *(lowercase)* | `True`, `False` |
| **Array** | `["a", "b"]` | `list` |
| **Object** | `{"key": "value"}` | `dict` |
| **Null** | `null` | `None` |

> **Common Gotcha:** In JSON, keys and strings **must** use double quotes (`"name"`), not single quotes (`'name'`), and there are no trailing commas allowed after the last item.

### Working with JSON in Python
Python has a built-in `json` module (no installation needed).

#### A. Convert Python $\leftrightarrow$ JSON String
```python
import json

# 1. Python dict -> JSON string (dumps = "dump string")
user = {"name": "Alex", "age": 24, "is_active": True}
json_text = json.dumps(user, indent=2)
print(json_text)

# 2. JSON string -> Python dict (loads = "load string")
raw_json = '{"name": "Alex", "age": 24}'
data = json.loads(raw_json)
print(data["name"])  # Output: Alex
```

#### B. Read & Write JSON Files
```python
import json

# Save Python dict to a .json file
with open("user.json", "w") as f:
    json.dump(user, f, indent=2)

# Read a .json file back into a Python dict
with open("user.json", "r") as f:
    loaded_user = json.load(f)
```

### JSON Cheat Sheet (Easy Way to Remember)
| Function | Direction | Think of the `s` as... |
| :--- | :--- | :--- |
| `json.dumps(data)` | Python $\rightarrow$ JSON **s**tring | **s**tring |
| `json.loads(text)` | JSON **s**tring $\rightarrow$ Python | **s**tring |
| `json.dump(data, file)` | Python $\rightarrow$ `.json` file | file |
| `json.load(file)` | `.json` file $\rightarrow$ Python | file |

---

## 3. Part 2: Pydantic (Data Validation Made Easy)

### Why do we need Pydantic if we already have `dict` and `json`?
A normal Python dictionary does **not** check your data. If an API or an AI model sends bad data:
- `"age": "twenty"` instead of `20` $\rightarrow$ your math crashes later.
- `"email"` is missing $\rightarrow$ `KeyError` crashes your app.

**Pydantic** solves this by letting you define a **blueprint (Model)** for your data. When data comes in, Pydantic automatically:
1. **Validates** that all required fields exist and have the right types.
2. **Converts** compatible types (e.g., `"25"` $\rightarrow$ `25`).
3. **Raises a clear error** (`ValidationError`) if something is genuinely wrong.

### Installing Pydantic
```bash
pip install pydantic
# or with uv:
uv add pydantic
```

### Step 1: Creating Your First Pydantic Model
Inherit from `BaseModel` and add Python type hints:

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    is_active: bool = True  # Default value (optional to pass)

# Valid data
u1 = User(name="Alex", age=24)
print(u1)              # name='Alex' age=24 is_active=True
print(u1.name)         # Alex

# Type conversion (coercion): "24" (str) automatically becomes 24 (int)!
u2 = User(name="Sam", age="24")
print(type(u2.age))    # <class 'int'>
```

### Step 2: What Happens on Bad Data?
```python
from pydantic import ValidationError

try:
    bad_user = User(name="Sam", age="not_a_number")
except ValidationError as e:
    print(e)
```
Pydantic immediately stops and tells you **exactly which field failed and why**, instead of letting bad data sneak into your program.

### Step 3: Optional Fields, Lists & Nested Models
Real-world data (and AI outputs) often have optional fields, lists, or objects inside objects:

```python
from typing import Optional
from pydantic import BaseModel

class Address(BaseModel):
    city: str
    country: str = "India"

class Student(BaseModel):
    name: str
    skills: list[str]
    nickname: Optional[str] = None  # Can be a string OR None
    address: Address                # Nested model!

student = Student(
    name="Riya",
    skills=["Python", "LLMs"],
    address={"city": "Delhi"}
)
print(student.address.city)  # Delhi
```

### Step 4: Adding Rules with `Field` & Custom Validators
Use `Field` to set rules like min/max values, string length, or helpful descriptions (LLMs actually read `description`!).

```python
from pydantic import BaseModel, Field, field_validator

class ProductReview(BaseModel):
    product_name: str = Field(min_length=2, description="Name of the product")
    rating: int = Field(ge=1, le=5, description="Rating from 1 to 5")
    comment: str

    @field_validator("comment")
    @classmethod
    def comment_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Comment cannot be blank")
        return value.strip()
```
- `gt` = greater than (`>`), `ge` = greater than or equal (`>=`)
- `lt` = less than (`<`), `le` = less than or equal (`<=`)

### Step 5: Converting Pydantic Models $\leftrightarrow$ Dict / JSON
Pydantic v2 makes converting back and forth super clean:

```python
# Model -> Python dict
data_dict = student.model_dump()

# Model -> JSON string
data_json = student.model_dump_json(indent=2)

# Python dict -> Model
s1 = Student.model_validate({"name": "Riya", "skills": ["AI"], "address": {"city": "Delhi"}})

# JSON string -> Model (very common when reading LLM responses!)
raw_llm_json = '{"name": "Riya", "skills": ["AI"], "address": {"city": "Delhi"}}'
s2 = Student.model_validate_json(raw_llm_json)
```

---

## 4. How Pydantic + JSON Work Together in AI (Real Example)

### The Problem: Plain Text Is Hard for Code to Use
Suppose you are building an AI customer support app. A user writes a messy complaint:
> *"Hi, I am Pratyush. My phone 9999999999 is not working, my email is abc@gmail.com and my laptop screen broke!"*

If the AI replies in a normal **plain string** like:
```text
"The customer name is Pratyush, email is abc@gmail.com, phone is 9999999999, issue is Electronics"
```
Your Python code **cannot** easily grab the name or email from that sentence to save it into a database or send an email!

### The Solution: Force AI to Reply in JSON + Read It with Pydantic
Instead of a messy sentence, we tell the AI to reply in **JSON**:
```json
{
  "name": "Pratyush",
  "email": "abc@gmail.com",
  "phone": "9999999999",
  "category": "Electronics"
}
```
Once we load this JSON into a **Pydantic model**, your code can simply do:
- `ticket.name` $\rightarrow$ `"Pratyush"`
- `ticket.email` $\rightarrow$ `"abc@gmail.com"`
- `ticket.phone` $\rightarrow$ `"9999999999"`
- `ticket.category` $\rightarrow$ `"Electronics"`

Now you can pass `ticket.email` to an email-sender function or save `ticket` straight to a database!

---

### Step-by-Step: How to Tell the LLM to Return This JSON

#### Step 1: Define Your Blueprint (`BaseModel`) & Generate Its Schema
First, create a Pydantic model for what you want, and convert it into a **JSON Schema** (a blueprint that explains the fields to the AI):

```python
from pydantic import BaseModel

class Ticket(BaseModel):
    name: str
    email: str
    phone: str
    category: str

# Convert the Pydantic model into a JSON Schema for the AI
schema = Ticket.model_json_schema()
```

#### Step 2: Write the System Prompt (Give Instructions to the AI)
We use a **system message** to tell the AI: *"Always reply in JSON matching this exact schema."*

```python
system_prompt = f"""
Extract the customer details and return output in JSON format matching this schema:
{schema}
"""

system_message = {
    "role": "system",
    "content": system_prompt
}
```

#### Step 3: Add the User Message (The Complaint)
```python
complaint_text = "Hi, I am Pratyush, email abc@gmail.com, phone 9999999999. My TV stopped working."

user_message = {
    "role": "user",
    "content": complaint_text
}

messages = [system_message, user_message]
```

#### Step 4: Call the LLM with `response_format` & Validate with Pydantic
When calling the AI API (like OpenAI), we set `response_format={"type": "json_object"}` so the model is forced to return valid JSON, and then we pass the AI's reply into `Ticket.model_validate_json(...)`:

```python
# 1. Send messages to the LLM and force JSON output
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    response_format={"type": "json_object"}
)

# 2. Get the raw JSON string from the AI
ai_json_output = response.choices[0].message.content

# 3. Validate & convert it into a clean Python object using Pydantic
ticket = Ticket.model_validate_json(ai_json_output)

# 4. Now use it easily in the rest of your code!
print(ticket.name)      # Pratyush
print(ticket.email)     # abc@gmail.com
print(ticket.category)  # Electronics
```

### Why This Pattern Is So Useful in AI Engineering
1. **Reliable Code:** You never have to guess or manually slice strings from an AI reply.
2. **Automatic Safety Check:** If the AI forgets a field like `email`, `Ticket.model_validate_json()` catches it immediately with a `ValidationError`.
3. **Works Everywhere:** The same idea powers **Structured Outputs**, **Tool / Function Calling**, and **FastAPI** backends.

---

## 5. Quick Revision Cheat Sheet

- **JSON** = Text format (`{ "key": "value" }`), uses double quotes, `true`/`false`/`null`.
- **`json.dumps()` / `json.loads()`** = Python $\leftrightarrow$ JSON **s**tring.
- **`json.dump()` / `json.load()`** = Python $\leftrightarrow$ `.json` file.
- **Pydantic `BaseModel`** = Python class that validates & converts data automatically.
- **`Field(...)`** = Add rules (`ge`, `le`, `min_length`) and `description` (great for LLMs).
- **`model_dump()` / `model_dump_json()`** = Pydantic model $\rightarrow$ dict / JSON string.
- **`model_validate()` / `model_validate_json()`** = dict / JSON string $\rightarrow$ Pydantic model.
- **AI Use Case** = Turn messy LLM text into reliable, type-safe Python objects.

