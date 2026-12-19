import time
import json
import os
from typing import Literal

import httpx
from pydantic import BaseModel, ValidationError


class Ticket(BaseModel):
    category: Literal["billing", "technical", "other"]
    priority: Literal["low", "medium", "high"]

def post_with_retry(url, headers, payload, attempts=3):
    for attempt in range(attempts):
        is_last = attempt == attempts - 1
        try:
            response = httpx.post(url, headers=headers, json=payload, timeout=30)
        except httpx.TransportError:
            if is_last:
                raise
        else:
            if response.status_code != 429 and response.status_code < 500:
                response.raise_for_status()
                return response
            if is_last:
                response.raise_for_status()
        time.sleep(2 ** attempt)

def classify(text: str, max_attempts: int = 3) -> Ticket:
    api_key = os.environ["GROQ_API_KEY"]

    system = (
        "Ты классифицируешь обращения клиентов. "
        "Верни только JSON строго по этой схеме: "
        + json.dumps(Ticket.model_json_schema())
    )

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": text},
    ]

    for _ in range(max_attempts):
        response = post_with_retry(
            "https://api.groq.com/openai/v1/chat/completions",
            {"Authorization": f"Bearer {api_key}"},
            {
                "model": "openai/gpt-oss-20b",
                "messages": messages,
                "response_format": {"type": "json_object"},
            },
        )
        content = response.json()["choices"][0]["message"]["content"]

        try:
            return Ticket.model_validate_json(content)
        except ValidationError as e:
            messages.append({"role": "assistant", "content": content})
            messages.append({
                "role": "user",
                "content": f"Ответ не прошёл проверку: {e}. Верни исправленный JSON по той же схеме.",
            })

    raise ValueError(f"Модель не вернула валидный ответ за {max_attempts} попытки")

if __name__ == "__main__":
    print(classify("Меня дважды списали за подписку, срочно верните деньги!"))
