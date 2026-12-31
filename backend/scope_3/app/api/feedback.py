
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from scope_1.app.database.connection import get_db
from scope_3.app.schemas.feedback import FeedbackCreate
from scope_3.app.services.feedback_service import submit_feedback


router = APIRouter(
    prefix="/api/scope-3/feedback",
    tags=["Scope 3 - Feedback"]
)


@router.post("/")
def create_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db)
):
    """
    Submit explicit human-provided feedback.
    """

    try:
        result = submit_feedback(
            db=db,
            feedback_data=feedback.model_dump()
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while submitting feedback."
        )
