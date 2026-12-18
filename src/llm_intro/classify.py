import json
import os
from typing import Literal

import httpx
from pydantic import BaseModel


class Ticket(BaseModel):
    category: Literal["billing", "technical", "other"]
    priority: Literal["low", "medium", "high"]


def classify(text: str) -> Ticket:
    api_key = os.environ["GROQ_API_KEY"]

    system = (
        "Ты классифицируешь обращения клиентов. "
        "Верни только JSON строго по этой схеме: "
        + json.dumps(Ticket.model_json_schema())
    )
    response = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "openai/gpt-oss-20b",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            "response_format": {"type": "json_object"},
        },
        timeout=30,
    )
    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"]

    return Ticket.model_validate_json(content)


if __name__ == "__main__":
    print(classify("Меня дважды списали за подписку, срочно верните деньги!"))
