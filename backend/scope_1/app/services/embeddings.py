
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

MODEL_NAME = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768


if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from backend/.env"
    )


client = genai.Client(api_key=API_KEY)


def generate_document_embeddings(texts):
    if not texts:
        return []

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=EMBEDDING_DIMENSION
        )
    )

    if not response.embeddings:
        raise ValueError(
            "Gemini returned no document embeddings."
        )

    embeddings = [
        embedding.values
        for embedding in response.embeddings
    ]

    if len(embeddings) != len(texts):
        raise ValueError(
            "Embedding count does not match input count."
        )

    for embedding in embeddings:
        if len(embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                "Unexpected embedding dimension."
            )

    return embeddings


def generate_query_embedding(text, conversation_id=None):
    if not text or not text.strip():
        raise ValueError(
            "Query text cannot be empty."
        )

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBEDDING_DIMENSION
        )
    )

    if not response.embeddings:
        raise ValueError(
            "Gemini returned no query embedding."
        )

    embedding = response.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            "Unexpected query embedding dimension."
        )

    if conversation_id is not None:
        track_response_usage(
            response=response,
            conversation_id=conversation_id,
            operation="query_embedding",
            model_name=MODEL_NAME
        )

    return embedding
