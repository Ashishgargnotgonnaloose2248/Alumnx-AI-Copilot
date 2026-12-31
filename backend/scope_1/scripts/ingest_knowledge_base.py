
import sys
import json
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy.orm import Session

from scope_1.app.database.connection import SessionLocal
from scope_1.app.database.models import KnowledgeChunk
from scope_1.app.services.embeddings import (
    generate_document_embeddings,
)


SCOPE_DIR = BACKEND_DIR / "scope_1"

CHUNKS_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "knowledge_base_chunks.jsonl"
)


def load_chunks():
    chunks = []

    with CHUNKS_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def store_chunks(chunks, embeddings, db: Session):
    stored_count = 0

    for chunk, embedding in zip(chunks, embeddings):

        existing_chunk = db.query(KnowledgeChunk).filter(
            KnowledgeChunk.chunk_id == chunk["chunk_id"]
        ).first()

        if existing_chunk:

            existing_chunk.section = chunk["section"]
            existing_chunk.subsection = chunk["subsection"]
            existing_chunk.start_paragraph = chunk["start_paragraph"]
            existing_chunk.end_paragraph = chunk["end_paragraph"]
            existing_chunk.content = chunk["text"]
            existing_chunk.embedding = embedding

        else:

            new_chunk = KnowledgeChunk(
                chunk_id=chunk["chunk_id"],
                section=chunk["section"],
                subsection=chunk["subsection"],
                start_paragraph=chunk["start_paragraph"],
                end_paragraph=chunk["end_paragraph"],
                content=chunk["text"],
                embedding=embedding,
            )

            db.add(new_chunk)

        stored_count += 1

    db.commit()

    return stored_count


def main():
    if not CHUNKS_PATH.exists():
        print("ERROR: Knowledge Base chunks file not found.")
        return

    db = SessionLocal()

    try:
        print("Loading Knowledge Base chunks...")

        chunks = load_chunks()

        if not chunks:
            print("No chunks found.")
            return

        print("Total chunks:", len(chunks))

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        print("\nGenerating Gemini embeddings...")

        embeddings = generate_document_embeddings(texts)

        print("Embeddings generated:", len(embeddings))
        print("Embedding dimensions:", len(embeddings[0]))

        print("\nStoring embeddings in PostgreSQL...")

        stored_count = store_chunks(
            chunks,
            embeddings,
            db
        )

        print("\n========== INGESTION COMPLETE ==========")
        print("Chunks processed:", stored_count)
        print("Database table: knowledge_chunks")
        print("Embedding dimensions: 768")

    except Exception as error:
        db.rollback()

        print("\nINGESTION FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)

    finally:
        db.close()


if __name__ == "__main__":
    main()
