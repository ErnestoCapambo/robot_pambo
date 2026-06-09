from fastapi import APIRouter
from pydantic import BaseModel
from app.use_cases.chat_use_case import handle_chat

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
def chat(req: ChatRequest):
    return handle_chat(req.message)