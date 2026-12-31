from google import genai
from config import api_key

client = genai.Client(
    api_key=api_key
)

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="What is rag"
)

print(response.text)
