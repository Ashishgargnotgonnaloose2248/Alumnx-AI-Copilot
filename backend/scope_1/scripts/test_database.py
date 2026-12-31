
import sys
from pathlib import Path

# Add the backend directory to Python's import path.
BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.database.connection import engine

from sqlalchemy import text


def main():
    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database()")
            )

            database_name = result.scalar()

            vector_result = connection.execute(
                text(
                    """
                    SELECT extversion
                    FROM pg_extension
                    WHERE extname = 'vector'
                    """
                )
            )

            vector_version = vector_result.scalar()

            print("Database connection successful!")
            print("Database:", database_name)

            if vector_version:
                print("pgvector version:", vector_version)
            else:
                print("WARNING: pgvector extension not found.")

    except Exception as error:
        print("Database connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    main()
