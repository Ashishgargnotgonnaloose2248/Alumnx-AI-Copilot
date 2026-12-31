
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from scope_1.app.database.connection import get_db
from scope_3.app.services.analytics_service import (
    get_feedback_analytics,
    get_usage_summary,
    get_usage_trends,
    get_conversation_analytics
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/scope-3/analytics",
    tags=["Scope 3 - Admin Analytics"]
)


@router.get("/")
def get_admin_analytics(db: Session = Depends(get_db)):
    """Return combined analytics for the admin dashboard."""

    try:
        feedback = get_feedback_analytics(db)

        return {
            "success": True,
            "feedback": feedback,
            "usage": {
                "summary": get_usage_summary(db),
                "trends": get_usage_trends(db)
            },
            "conversations": get_conversation_analytics(db)
        }

    except Exception:
        logger.exception("Failed to generate admin analytics.")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate admin analytics."
        )
