from pydantic import BaseModel
from typing import List, Optional

class MessageCreate(BaseModel):
    session_id: str
    content: str

class ChatResponse(BaseModel):
    reply: str
    citations: List[str]

class EvaluationScore(BaseModel):
    evaluation_id: int
    score: int
