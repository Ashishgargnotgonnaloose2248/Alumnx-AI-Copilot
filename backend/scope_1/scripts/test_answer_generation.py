
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.services.retrieval import retrieve_relevant_chunks
from scope_1.app.services.answer_generation import (
    generate_grounded_answer,
)


def main():
    question = "What is Vijender Pochampally's personal mobile number?"

    print("Question:", question)
    print("\nRetrieving relevant Knowledge Base chunks...")

    try:
        retrieved_chunks = retrieve_relevant_chunks(
            question,
            top_k=5
        )

        print("Chunks retrieved:", len(retrieved_chunks))

        print("\nGenerating grounded answer...")

        answer = generate_grounded_answer(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        print("\n========== GENERATED ANSWER ==========")
        print(answer)

    except Exception as error:
        print("\nANSWER GENERATION FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)


if __name__ == "__main__":
    main()
