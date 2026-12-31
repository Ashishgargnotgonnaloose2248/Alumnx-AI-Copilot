
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from scope_1.app.database.connection import get_db
from scope_3.app.schemas.sentiment import SentimentEvaluateRequest
from scope_3.app.services.sentiment_service import (
    evaluate_and_save_sentiment
)


router = APIRouter(
    prefix="/api/scope-3/sentiment",
    tags=["Scope 3 - Sentiment"]
)


@router.post("/evaluate")
def evaluate_sentiment(
    request: SentimentEvaluateRequest,
    db: Session = Depends(get_db)
):
    try:
        conversation = db.execute(
            text("""
                SELECT id
                FROM conversations
                WHERE id = :conversation_id
            """),
            {"conversation_id": request.conversation_id}
        ).first()

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        if request.message_id is not None:
            message = db.execute(
                text("""
                    SELECT id, role, content
                    FROM chat_messages
                    WHERE id = :message_id
                      AND conversation_id = :conversation_id
                """),
                {
                    "message_id": request.message_id,
                    "conversation_id": request.conversation_id
                }
            ).mappings().first()

            if not message:
                raise HTTPException(
                    status_code=404,
                    detail="Message not found in this conversation."
                )

            if message["role"] != "user":
                raise HTTPException(
                    status_code=400,
                    detail="Sentiment can only be evaluated for user messages."
                )

            feedback_exists = db.execute(
                text("""
                    SELECT id
                    FROM user_feedback
                    WHERE conversation_id = :conversation_id
                      AND message_id = :message_id
                    LIMIT 1
                """),
                {
                    "conversation_id": request.conversation_id,
                    "message_id": request.message_id
                }
            ).first()

            text_content = message["content"]

        else:
            message = db.execute(
                text("""
                    SELECT id, content
                    FROM chat_messages
                    WHERE conversation_id = :conversation_id
                      AND role = 'user'
                    ORDER BY created_at DESC, id DESC
                    LIMIT 1
                """),
                {"conversation_id": request.conversation_id}
            ).mappings().first()

            if not message:
                raise HTTPException(
                    status_code=404,
                    detail="No user messages found in this conversation."
                )

            feedback_exists = db.execute(
                text("""
                    SELECT id
                    FROM user_feedback
                    WHERE conversation_id = :conversation_id
                    LIMIT 1
                """),
                {"conversation_id": request.conversation_id}
            ).first()

            request.message_id = message["id"]
            text_content = message["content"]

        if feedback_exists:
            return {
                "success": True,
                "skipped": True,
                "reason": "Human feedback already exists.",
                "source": "human_provided"
            }

        return evaluate_and_save_sentiment(
            text_content=text_content,
            conversation_id=request.conversation_id,
            message_id=request.message_id
        )

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during sentiment evaluation."
        )
