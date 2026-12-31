
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.services.retrieval import retrieve_relevant_chunks


def main():
    question = "Who is the founder of Alumnx AI and what is his background?"

    print("Question:", question)
    print("\nSearching Knowledge Base...")

    try:
        results = retrieve_relevant_chunks(question, top_k=5)

        if not results:
            print("No relevant chunks found.")
            return

        print("\n========== RETRIEVAL RESULTS ==========")

        for index, chunk in enumerate(results, start=1):
            print(f"\nResult {index}")
            print("Chunk ID:", chunk["chunk_id"])
            print("Section:", chunk["section"])
            print("Similarity:", round(float(chunk["similarity"]), 4))
            print("Content:", chunk["content"][:500])

    except Exception as error:
        print("\nRETRIEVAL FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)


if __name__ == "__main__":
    main()
