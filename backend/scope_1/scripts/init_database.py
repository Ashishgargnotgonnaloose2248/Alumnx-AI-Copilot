
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.database.connection import Base, engine
from scope_1.app.database.models import KnowledgeChunk


def main():
    try:
        print("Creating Scope 1 database tables...")

        Base.metadata.create_all(bind=engine)

        print("Database tables created successfully!")
        print("Table: knowledge_chunks")
        print("Embedding dimensions: 768")

    except Exception as error:
        print("Database initialization failed.")
        print("Error:", error)


if __name__ == "__main__":
    main()
