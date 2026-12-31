
from sqlalchemy import text

from scope_1.app.database.connection import SessionLocal
from scope_1.app.services.embeddings import (
    generate_query_embedding
)


def retrieve_relevant_chunks(
    question,
    top_k=5,
    min_similarity=0.70,
    conversation_id=None
):
    if not question or not question.strip():
        return []

    query_embedding = generate_query_embedding(
        question,
        conversation_id=conversation_id
    )

    embedding_string = "[" + ",".join(
        str(value) for value in query_embedding
    ) + "]"

    db = SessionLocal()

    try:
        query = text(
            """
            SELECT
                chunk_id,
                section,
                subsection,
                content,
                1 - (embedding <=> CAST(:embedding AS vector))
                AS similarity
            FROM knowledge_chunks
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> CAST(:embedding AS vector)
            LIMIT :top_k
            """
        )

        results = db.execute(
            query,
            {
                "embedding": embedding_string,
                "top_k": top_k
            }
        ).mappings().all()

        return [
            dict(result)
            for result in results
            if float(result["similarity"]) >= min_similarity
        ]

    finally:
        db.close()
