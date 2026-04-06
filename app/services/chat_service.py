import uuid
from sqlalchemy.orm import Session

from app import models


def generate_context_reply(user_message: str, recent_messages: list[models.ChatMessage]) -> str:
    if not recent_messages:
        return f"첫 대화입니다. 당신이 보낸 메시지는 '{user_message}' 입니다."

    recent_summary = " | ".join(
        [f"{msg.role}: {msg.content}" for msg in recent_messages[-4:]]
    )

    return (
        f"문맥을 반영한 임시 답변입니다.\n"
        f"최근 대화: {recent_summary}\n"
        f"이번 질문: {user_message}"
    )


def create_chat(db: Session, session_id: str | None, user_message: str):
    if not session_id:
        session_id = str(uuid.uuid4())

    recent_messages = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .order_by(models.ChatMessage.created_at.asc())
        .all()
    )

    user_chat = models.ChatMessage(
        session_id=session_id,
        role="user",
        content=user_message
    )
    db.add(user_chat)
    db.commit()
    db.refresh(user_chat)

    assistant_reply = generate_context_reply(user_message, recent_messages)

    assistant_chat = models.ChatMessage(
        session_id=session_id,
        role="assistant",
        content=assistant_reply
    )
    db.add(assistant_chat)
    db.commit()
    db.refresh(assistant_chat)

    history_count = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .count()
    )

    return {
        "session_id": session_id,
        "user_message": user_message,
        "assistant_message": assistant_reply,
        "history_count": history_count
    }


def get_all_messages(db: Session):
    return db.query(models.ChatMessage).order_by(models.ChatMessage.created_at.asc()).all()


def get_messages_by_session(db: Session, session_id: str):
    return (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .order_by(models.ChatMessage.created_at.asc())
        .all()
    )


def delete_messages_by_session(db: Session, session_id: str):
    messages = db.query(models.ChatMessage).filter(models.ChatMessage.session_id == session_id)
    deleted_count = messages.count()
    messages.delete()
    db.commit()
    return {"session_id": session_id, "deleted_count": deleted_count}