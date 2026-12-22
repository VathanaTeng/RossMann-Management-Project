
import os
from pathlib import Path
from google import genai
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("CHAT_MODEL")

print("Testing model:", model)

try:
    response = client.models.generate_content(
        model=model,
        contents="こんにちは。自己紹介してください。"
    )

    print(response.text)

except Exception as e:
    print(e)
