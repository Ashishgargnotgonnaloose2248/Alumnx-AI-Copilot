
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_feedback_summary(db: Session) -> dict:
    """Get counts for Happy, Neutral and Not Happy feedback."""

    rows = db.execute(
        text("""
            SELECT
                feedback_type,
                COUNT(*) AS total
            FROM user_feedback
            GROUP BY feedback_type
        """)
    ).mappings().all()

    counts = {
        "happy": 0,
        "neutral": 0,
        "not_happy": 0
    }

    for row in rows:
        counts[row["feedback_type"]] = row["total"]

    return {
        "total_feedback": sum(counts.values()),
        "counts": counts
    }


def get_feedback_category_breakdown(db: Session) -> list:
    """Get feedback counts grouped by category."""

    rows = db.execute(
        text("""
            SELECT
                COALESCE(fc.category_name, 'uncategorized') AS category,
                COUNT(uf.id) AS total
            FROM user_feedback uf
            LEFT JOIN feedback_categories fc
                ON uf.category_id = fc.id
            GROUP BY fc.category_name
            ORDER BY total DESC
        """)
    ).mappings().all()

    return [
        {
            "category": row["category"],
            "total": row["total"]
        }
        for row in rows
    ]


def get_sentiment_source_breakdown(db: Session) -> dict:
    """Keep human feedback and AI sentiment clearly separated."""

    human_rows = db.execute(
        text("""
            SELECT
                feedback_type AS sentiment,
                COUNT(*) AS total
            FROM user_feedback
            GROUP BY feedback_type
        """)
    ).mappings().all()

    ai_rows = db.execute(
        text("""
            SELECT
                sentiment,
                COUNT(*) AS total
            FROM conversation_sentiment
            GROUP BY sentiment
        """)
    ).mappings().all()

    return {
        "human_provided": [
            {
                "sentiment": row["sentiment"],
                "total": row["total"]
            }
            for row in human_rows
        ],
        "ai_evaluated": [
            {
                "sentiment": row["sentiment"],
                "total": row["total"]
            }
            for row in ai_rows
        ]
    }


def get_feedback_trends(db: Session) -> list:
    """Get daily feedback counts for the admin dashboard."""

    rows = db.execute(
        text("""
            SELECT
                DATE(created_at) AS date,
                feedback_type,
                COUNT(*) AS total
            FROM user_feedback
            GROUP BY DATE(created_at), feedback_type
            ORDER BY date ASC
        """)
    ).mappings().all()

    trends = {}

    for row in rows:
        date_key = row["date"].isoformat()

        if date_key not in trends:
            trends[date_key] = {
                "date": date_key,
                "happy": 0,
                "neutral": 0,
                "not_happy": 0
            }

        trends[date_key][row["feedback_type"]] = row["total"]

    return list(trends.values())


def get_feedback_analytics(db: Session) -> dict:
    """Combine feedback analytics into one dashboard response."""

    return {
        "feedback_summary": get_feedback_summary(db),
        "category_breakdown": get_feedback_category_breakdown(db),
        "sentiment_sources": get_sentiment_source_breakdown(db),
        "feedback_trends": get_feedback_trends(db)
    }


def get_usage_summary(db: Session) -> dict:
    """Get overall token and estimated cost statistics."""

    row = db.execute(
        text("""
            SELECT
                COALESCE(SUM(input_tokens), 0) AS input_tokens,
                COALESCE(SUM(output_tokens), 0) AS output_tokens,
                COALESCE(SUM(total_tokens), 0) AS total_tokens,
                COALESCE(SUM(estimated_cost_usd), 0) AS estimated_cost_usd,
                COALESCE(SUM(actual_cost_usd), 0) AS actual_cost_usd,
                COUNT(*) AS total_operations
            FROM ai_usage
        """)
    ).mappings().one()

    return {
        "input_tokens": int(row["input_tokens"]),
        "output_tokens": int(row["output_tokens"]),
        "total_tokens": int(row["total_tokens"]),
        "estimated_cost_usd": float(row["estimated_cost_usd"]),
        "actual_cost_usd": float(row["actual_cost_usd"]),
        "total_operations": row["total_operations"]
    }


def get_usage_trends(db: Session) -> list:
    """Get daily token usage and cost trends."""

    rows = db.execute(
        text("""
            SELECT
                DATE(created_at) AS date,
                SUM(input_tokens) AS input_tokens,
                SUM(output_tokens) AS output_tokens,
                SUM(total_tokens) AS total_tokens,
                SUM(estimated_cost_usd) AS estimated_cost_usd
            FROM ai_usage
            GROUP BY DATE(created_at)
            ORDER BY date ASC
        """)
    ).mappings().all()

    return [
        {
            "date": row["date"].isoformat(),
            "input_tokens": int(row["input_tokens"] or 0),
            "output_tokens": int(row["output_tokens"] or 0),
            "total_tokens": int(row["total_tokens"] or 0),
            "estimated_cost_usd": float(
                row["estimated_cost_usd"] or 0
            )
        }
        for row in rows
    ]


def get_conversation_analytics(db: Session) -> dict:
    """Get conversation and message activity statistics."""

    summary = db.execute(
        text("""
            SELECT
                COUNT(*) AS total_conversations,
                COUNT(*) FILTER (
                    WHERE DATE(created_at) = CURRENT_DATE
                ) AS conversations_today,
                COUNT(*) FILTER (
                    WHERE created_at >= NOW() - INTERVAL '7 days'
                ) AS conversations_last_7_days
            FROM conversations
        """)
    ).mappings().one()

    messages = db.execute(
        text("""
            SELECT
                COUNT(*) AS total_messages,
                COUNT(*) FILTER (
                    WHERE role = 'user'
                ) AS user_messages,
                COUNT(*) FILTER (
                    WHERE role = 'assistant'
                ) AS assistant_messages
            FROM chat_messages
        """)
    ).mappings().one()

    return {
        "total_conversations": summary["total_conversations"],
        "conversations_today": summary["conversations_today"],
        "conversations_last_7_days": summary[
            "conversations_last_7_days"
        ],
        "total_messages": messages["total_messages"],
        "user_messages": messages["user_messages"],
        "assistant_messages": messages["assistant_messages"]
    }
