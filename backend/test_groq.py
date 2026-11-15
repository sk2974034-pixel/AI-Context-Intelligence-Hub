import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing from backend/.env")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": "Reply exactly with: Groq is working",
            }
        ],
        temperature=0,
        max_tokens=20,
    )

    print("Groq connection successful")
    print("Model:", model)
    print("Response:", response.choices[0].message.content)

except Exception as error:
    print("Groq connection failed")
    print("Error type:", type(error).__name__)
    print("Error:", str(error))
