from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Literal
from agent import SHLAgent

app = FastAPI(title="SHL Conversational Assessment Recommender")

agent = SHLAgent()


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    response = agent.respond([m.dict() for m in req.messages])

    return {
        "reply": response["reply"],
        "recommendations": response["recommendations"],
        "end_of_conversation": response["end_of_conversation"],
    }