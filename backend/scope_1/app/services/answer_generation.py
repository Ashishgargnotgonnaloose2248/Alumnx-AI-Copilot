
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from scope_1.app.services.usage_tracking import (
    track_response_usage
)


BACKEND_DIR = Path(__file__).resolve().parents[3]

load_dotenv(BACKEND_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from backend/.env"
    )


client = genai.Client(api_key=API_KEY)


FALLBACK_ANSWER = (
    "I'm sorry, but this information isn't available in our "
    "Alumnx AI Labs Knowledge Base. "
    "I'd be happy to help with any other questions "
    "about Alumnx AI Labs."
)


PRIVACY_FALLBACK = (
    "Sorry, I can't share private personal information, "
    "as we respect everyone's privacy. "
    "If you'd like to connect with the Alumnx AI Labs team, "
    "I can help you find the official contact information "
    "available in our Knowledge Base."
)


PRIVACY_KEYWORDS = [
    "personal mobile number",
    "private mobile number",
    "personal phone number",
    "private phone number",
    "personal number",
    "private number",
    "home address",
    "personal address",
    "private email",
    "personal email",
]


def generate_grounded_answer(
    question,
    retrieved_chunks,
    conversation_history=None,
    conversation_id=None
):
    if not question or not question.strip():
        return "Please enter a valid question."

    question_lower = question.lower()

        # Handle simple greetings and conversational messages.
    normalized_question = question_lower.strip(
        " \t\n\r.!?,"
    )

    greetings = {
        "hi",
        "hello",
        "hey",
        "hi there",
        "hello there",
        "hey there",
        "good morning",
        "good afternoon",
        "good evening",
        "how are you",
    }

    acknowledgements = {
        "thankss"
        "thanks",
        "thank you",
        "thanks a lot",
        "thank you so much",
    }

    if normalized_question in greetings:
        return (
            "Hello! Welcome to Alumnx AI Labs. "
            "How can I help you today?"
        )

    if normalized_question in acknowledgements:
        return (
            "You're very welcome! "
            "I'm happy to help. "
            "Feel free to ask me anything about Alumnx AI Labs."
        )

    if any(
        keyword in question_lower
        for keyword in PRIVACY_KEYWORDS
    ):
        return PRIVACY_FALLBACK

    if not retrieved_chunks:
        return FALLBACK_ANSWER

    context_parts = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        context_parts.append(
            f"""
Source {index}
Section: {chunk["section"]}
Subsection: {chunk.get("subsection") or "N/A"}
Content: {chunk["content"]}
"""
        )

    knowledge_context = "\n".join(context_parts)

    history_context = ""

    if conversation_history:
        history_parts = []

        for message in conversation_history:
            role = message.get("role", "user")
            content = message.get("content", "")

            if content:
                history_parts.append(
                    f"{role.upper()}: {content}"
                )

        history_context = "\n".join(history_parts)

    prompt = f"""
You are the official AI assistant for Alumnx AI Labs.

Your job is to answer user questions using ONLY the
provided Knowledge Base context.

STRICT RULES:

1. Use only facts explicitly supported by the provided context.
2. Never invent company information, programs, prices,
   dates, people, or contact details.
3. Do not use your general knowledge to fill missing information.
4. Conversation history may help you understand follow-up
   questions, but it is NOT a source of factual information.
5. If the answer is not available in the provided context,
   respond exactly:
   "{FALLBACK_ANSWER}"
6. If only part of the answer is available, provide that
   information and clearly state what is unavailable.
7. Give clear, concise and helpful answers.
8. Do not mention internal retrieval scores or embeddings.
9. Maintain a warm, professional and conversational tone.

CONVERSATION HISTORY:
{history_context if history_context else "No previous conversation."}

KNOWLEDGE BASE CONTEXT:
{knowledge_context}

CURRENT USER QUESTION:
{question}

ANSWER:
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=500
        )
    )

    if conversation_id is not None:
        track_response_usage(
            response=response,
            conversation_id=conversation_id,
            operation="answer_generation",
            model_name=MODEL_NAME
        )

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    return response.text.strip()
