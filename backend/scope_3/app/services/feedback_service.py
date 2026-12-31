
from sqlalchemy import text
from sqlalchemy.orm import Session


def submit_feedback(
    db: Session,
    feedback_data: dict
) -> dict:
    """
    Save human-provided feedback for a conversation.
    """

    conversation_id = feedback_data["conversation_id"]
    message_id = feedback_data.get("message_id")
    category_id = feedback_data.get("category_id")

    # 1. Verify that the conversation exists.
    conversation = db.execute(
        text("""
            SELECT id
            FROM conversations
            WHERE id = :conversation_id
        """),
        {"conversation_id": conversation_id}
    ).first()

    if not conversation:
        raise ValueError("Conversation not found.")

    # 2. Verify that the message belongs to this conversation.
    if message_id is not None:
        message = db.execute(
            text("""
                SELECT id
                FROM chat_messages
                WHERE id = :message_id
                  AND conversation_id = :conversation_id
            """),
            {
                "message_id": message_id,
                "conversation_id": conversation_id
            }
        ).first()

        if not message:
            raise ValueError(
                "Message not found in the specified conversation."
            )

    # 3. Verify the feedback category if supplied.
    if category_id is not None:
        category = db.execute(
            text("""
                SELECT id
                FROM feedback_categories
                WHERE id = :category_id
            """),
            {"category_id": category_id}
        ).first()

        if not category:
            raise ValueError("Feedback category not found.")

    # 4. Insert human-provided feedback.
    try:
        result = db.execute(
            text("""
                INSERT INTO user_feedback (
                    conversation_id,
                    message_id,
                    feedback_type,
                    category_id,
                    comments,
                    source
                )
                VALUES (
                    :conversation_id,
                    :message_id,
                    :feedback_type,
                    :category_id,
                    :comments,
                    'human_provided'
                )
                RETURNING id, created_at
            """),
            {
                "conversation_id": conversation_id,
                "message_id": message_id,
                "feedback_type": feedback_data["feedback_type"],
                "category_id": category_id,
                "comments": feedback_data.get("comments")
            }
        ).mappings().one()

        db.commit()

        return {
            "success": True,
            "feedback_id": result["id"],
            "conversation_id": conversation_id,
            "feedback_type": feedback_data["feedback_type"],
            "source": "human_provided",
            "created_at": result["created_at"]
        }

    except Exception:
        db.rollback()
        raise
