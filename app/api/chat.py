from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse, ChatMessageResponse
from app.services.chat_service import (
    create_chat,
    get_all_messages,
    get_messages_by_session,
    delete_messages_by_session,
)

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    return create_chat(db, req.session_id, req.message)


@router.get("/history", response_model=list[ChatMessageResponse])
def chat_history(db: Session = Depends(get_db)):
    return get_all_messages(db)


@router.get("/history/{session_id}", response_model=list[ChatMessageResponse])
def chat_history_by_session(session_id: str, db: Session = Depends(get_db)):
    return get_messages_by_session(db, session_id)


@router.delete("/history/{session_id}")
def delete_chat_history(session_id: str, db: Session = Depends(get_db)):
    return delete_messages_by_session(db, session_id)