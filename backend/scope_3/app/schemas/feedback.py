
from typing import Literal, Optional

from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    conversation_id: int = Field(gt=0)

    message_id: Optional[int] = Field(
        default=None,
        gt=0
    )

    feedback_type: Literal[
        "happy",
        "neutral",
        "not_happy"
    ]

    category_id: Optional[int] = Field(
        default=None,
        gt=0
    )

    comments: Optional[str] = Field(
        default=None,
        max_length=2000
    )
