
from datetime import datetime, timezone

from scope_1.app.database.connection import SessionLocal
from scope_1.app.database.models import Conversation, ChatMessage


def create_conversation(title=None):
    db = SessionLocal()

    try:
        conversation = Conversation(
            title=title or "New Conversation"
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return {
            "conversation_id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def save_message(conversation_id, role, content):
    if role not in ["user", "assistant"]:
        raise ValueError("Role must be user or assistant.")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty.")

    db = SessionLocal()

    try:
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()

        if not conversation:
            raise ValueError("Conversation not found.")

        message = ChatMessage(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        db.add(message)
        conversation.updated_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(message)

        return {
            "message_id": message.id,
            "conversation_id": message.conversation_id,
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_conversation_history(conversation_id, limit=20):
    db = SessionLocal()

    try:
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()

        if not conversation:
            raise ValueError("Conversation not found.")

        messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.conversation_id == conversation_id
            )
            .order_by(
                ChatMessage.created_at.desc(),
                ChatMessage.id.desc()
            )
            .limit(limit)
            .all()
        )

        messages.reverse()

        return [
            {
                "message_id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at
            }
            for message in messages
        ]

    finally:
        db.close()
