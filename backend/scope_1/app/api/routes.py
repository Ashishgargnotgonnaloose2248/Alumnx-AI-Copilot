
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from scope_1.app.services.conversation import (
    create_conversation,
    get_conversation_history
)
from scope_1.app.services.chat import send_message


router = APIRouter(
    prefix="/api/scope-1",
    tags=["Scope 1 - Knowledge Chat"]
)


class CreateConversationRequest(BaseModel):
    title: str | None = None


class ChatRequest(BaseModel):
    conversation_id: int
    message: str = Field(min_length=1, max_length=5000)


@router.post("/conversations")
def create_new_conversation(request: CreateConversationRequest):
    try:
        return create_conversation(title=request.title)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not create conversation."
        ) from error


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        return send_message(
            conversation_id=request.conversation_id,
            question=request.message
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        ) from error


@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int):
    try:
        history = get_conversation_history(
            conversation_id=conversation_id,
            limit=100
        )

        return {
            "conversation_id": conversation_id,
            "messages": history
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve conversation."
        ) from error
