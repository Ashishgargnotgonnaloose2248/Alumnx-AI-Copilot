
from typing import Optional

from pydantic import BaseModel, Field


class SentimentEvaluateRequest(BaseModel):
    conversation_id: int = Field(gt=0)
    message_id: Optional[int] = Field(default=None, gt=0)
