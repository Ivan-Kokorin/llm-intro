import os
import httpx

api_key = os.environ["GROQ_API_KEY"]

response = httpx.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "openai/gpt-oss-20b",
        "messages": [{"role": "user", "content": "Объясни, что такое токен, одной фразой."}],
    },
    timeout=30,
)

response.raise_for_status()

print(response.json()["choices"][0]["message"]["content"])
