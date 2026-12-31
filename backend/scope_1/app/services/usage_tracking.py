
import logging
from decimal import Decimal

from sqlalchemy import text

from scope_1.app.database.connection import SessionLocal


logger = logging.getLogger(__name__)


def get_token_counts(response, operation):
    metadata = getattr(response, "usage_metadata", None)

    if metadata is not None:
        input_tokens = int(
            getattr(metadata, "prompt_token_count", 0) or 0
        )
        output_tokens = int(
            getattr(metadata, "candidates_token_count", 0) or 0
        )
        total_tokens = getattr(metadata, "total_token_count", None)

        if total_tokens is not None or input_tokens or output_tokens:
            return {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": int(
                    total_tokens
                    if total_tokens is not None
                    else input_tokens + output_tokens
                ),
                "billable_character_count": 0
            }

    if "embedding" in operation.lower():
        response_metadata = getattr(response, "metadata", None)

        character_count = int(
            getattr(
                response_metadata,
                "billable_character_count",
                0
            ) or 0
        )

        embeddings = getattr(response, "embeddings", None) or []

        token_count = 0

        for embedding in embeddings:
            statistics = getattr(
                embedding,
                "statistics",
                None
            )

            count = getattr(
                statistics,
                "token_count",
                None
            )

            if count is not None:
                token_count += int(count)

        if token_count or character_count:
            return {
                "input_tokens": token_count,
                "output_tokens": 0,
                "total_tokens": token_count,
                "billable_character_count": character_count
            }

    logger.warning(
        "Usage metadata unavailable for operation: %s",
        operation
    )

    return None


def track_response_usage(
    response,
    conversation_id,
    operation,
    model_name
):
    token_counts = get_token_counts(
        response,
        operation
    )

    if token_counts is None:
        return False

    db = SessionLocal()

    try:
        db.execute(
            text(
                """
                INSERT INTO ai_usage (
                    conversation_id,
                    operation,
                    model_name,
                    input_tokens,
                    output_tokens,
                    total_tokens,
                    estimated_cost_usd,
                    actual_cost_usd,
                    billing_tier,
                    billable_character_count
                )
                VALUES (
                    :conversation_id,
                    :operation,
                    :model_name,
                    :input_tokens,
                    :output_tokens,
                    :total_tokens,
                    :estimated_cost_usd,
                    :actual_cost_usd,
                    :billing_tier,
                    :billable_character_count
                )
                """
            ),
            {
                "conversation_id": conversation_id,
                "operation": operation,
                "model_name": model_name,
                "input_tokens": token_counts["input_tokens"],
                "output_tokens": token_counts["output_tokens"],
                "total_tokens": token_counts["total_tokens"],
                "estimated_cost_usd": Decimal("0"),
                "actual_cost_usd": Decimal("0"),
                "billing_tier": "free",
                "billable_character_count": (
                    token_counts["billable_character_count"]
                )
            }
        )

        db.commit()
        return True

    except Exception:
        db.rollback()
        logger.exception("Failed to save AI usage information.")
        return False

    finally:
        db.close()
