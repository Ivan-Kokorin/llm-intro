from typing import Literal
from pydantic import BaseModel, ValidationError


class Ticket(BaseModel):
    category: Literal["billing", "technical", "other"]
    priority: Literal["low", "medium", "high"]


cases = [
    '{"category": "billing", "priority": "high"}',
    '{"category": "pizza", "priority": "high"}',
    '{"category": "billing"}',
]

for raw in cases:
    try:
        ticket = Ticket.model_validate_json(raw)
        print("OK:", ticket)
    except ValidationError as e:
        print("ОШИБКА:", e)
