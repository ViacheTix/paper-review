from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, ChatSession, ChatMessage
from models import MessageCreate, ChatResponse
from rag import hybrid_search, generate_answer
import uuid

router = APIRouter()

@router.post("/session")
def create_session(db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())
    new_session = ChatSession(id=session_id)
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return {"session_id": session_id}

@router.post("/", response_model=ChatResponse)
async def chat(message: MessageCreate, db: Session = Depends(get_db)):
    # Verify session exists
    session = db.query(ChatSession).filter(ChatSession.id == message.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    # Get chat history
    history = db.query(ChatMessage).filter(ChatMessage.session_id == message.session_id).order_by(ChatMessage.created_at).all()
    
    # Save user message
    user_msg = ChatMessage(session_id=message.session_id, role="user", content=message.content)
    db.add(user_msg)
    db.commit()
    
    # Perform RAG
    context_docs = hybrid_search(message.content)
    
    # Generate Response
    reply = generate_answer(message.content, history, context_docs)
    
    # Save model response
    model_msg = ChatMessage(session_id=message.session_id, role="model", content=reply)
    db.add(model_msg)
    db.commit()
    
    citations = [doc['filename'] for doc in context_docs]
    
    return {"reply": reply, "citations": list(set(citations))}

@router.get("/{session_id}")
def get_history(session_id: str, db: Session = Depends(get_db)):
    history = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at).all()
    return {"messages": [{"role": msg.role, "content": msg.content} for msg in history]}
