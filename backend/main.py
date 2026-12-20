import os

from dotenv import load_dotenv

load_dotenv()  # LangSmith env vars graph import se pehle load hon

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from graph import chat

app = FastAPI(title="E-commerce Support Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default"


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    reply, route = chat(req.message, req.thread_id)
    return {"reply": reply, "agent": route}
