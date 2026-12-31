
import json
import logging
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from sqlalchemy import text

from scope_1.app.database.connection import SessionLocal
from scope_1.app.services.usage_tracking import track_response_usage


logger = logging.getLogger(__name__)

BACKEND_DIR = Path(__file__).resolve().parents[3]

load_dotenv(BACKEND_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from backend/.env"
    )

client = genai.Client(api_key=API_KEY)


def generate_sentiment_response(text_content: str):
    """Generate a sentiment classification using Gemini."""

    if not text_content or not text_content.strip():
        raise ValueError("Text content cannot be empty.")

    prompt = f"""
Analyze the sentiment of the following user message.

Classify it into exactly one category:
- positive
- neutral
- negative

Return ONLY valid JSON:
{{
    "sentiment": "positive",
    "confidence": 0.95
}}

Rules:
1. Confidence must be between 0 and 1.
2. Judge only the sentiment expressed in the message.
3. Treat ordinary factual questions as neutral.
4. Do not infer emotions without evidence.
5. Return JSON only.

USER MESSAGE:
{text_content}
"""

    return client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            max_output_tokens=100,
            response_mime_type="application/json"
        )
    )


def parse_sentiment_response(response) -> dict:
    """Validate and parse Gemini's sentiment response."""

    if not response.text:
        raise ValueError(
            "Gemini returned an empty sentiment response."
        )

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned invalid sentiment JSON."
        ) from error

    sentiment = result.get("sentiment")
    confidence = result.get("confidence")

    if sentiment not in {
        "positive",
        "neutral",
        "negative"
    }:
        raise ValueError("Invalid sentiment category.")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        raise ValueError("Invalid sentiment confidence.")

    return {
        "sentiment": sentiment,
        "confidence": round(float(confidence), 4)
    }


def save_sentiment(
    conversation_id: int,
    message_id: Optional[int],
    sentiment_result: dict
) -> dict:
    """Save AI-evaluated sentiment in a separate table."""

    db = SessionLocal()

    try:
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

        result = db.execute(
            text("""
                INSERT INTO conversation_sentiment (
                    conversation_id,
                    message_id,
                    sentiment,
                    confidence,
                    source,
                    model_name
                )
                VALUES (
                    :conversation_id,
                    :message_id,
                    :sentiment,
                    :confidence,
                    'ai_evaluated',
                    :model_name
                )
                RETURNING id, created_at
            """),
            {
                "conversation_id": conversation_id,
                "message_id": message_id,
                "sentiment": sentiment_result["sentiment"],
                "confidence": sentiment_result["confidence"],
                "model_name": MODEL_NAME
            }
        ).mappings().one()

        db.commit()

        return {
            "sentiment_id": result["id"],
            "created_at": result["created_at"]
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def evaluate_and_save_sentiment(
    text_content: str,
    conversation_id: int,
    message_id: Optional[int] = None
) -> dict:
    """Analyze sentiment, save the result, and track token usage."""

    response = generate_sentiment_response(text_content)

    sentiment_result = parse_sentiment_response(response)

    saved_result = save_sentiment(
        conversation_id=conversation_id,
        message_id=message_id,
        sentiment_result=sentiment_result
    )

    usage_saved = track_response_usage(
        response=response,
        conversation_id=conversation_id,
        operation="sentiment_analysis",
        model_name=MODEL_NAME
    )

    if not usage_saved:
        logger.warning(
            "Sentiment was saved, but token usage tracking failed."
        )

    return {
        "success": True,
        **sentiment_result,
        "source": "ai_evaluated",
        "sentiment_id": saved_result["sentiment_id"],
        "usage_tracked": usage_saved
    }
