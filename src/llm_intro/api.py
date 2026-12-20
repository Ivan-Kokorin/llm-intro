import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from llm_intro.classify import Ticket, classify

app = FastAPI()

class TicketRequest(BaseModel):
    text: str


@app.post("/classify", response_model=Ticket)
def classify_endpoint(request: TicketRequest) -> Ticket:
    try:
        return classify(request.text)
    except (httpx.HTTPError, ValueError) as e:
        raise HTTPException(status_code=502, detail=f"Ошибка обращения к модели: {e}")
