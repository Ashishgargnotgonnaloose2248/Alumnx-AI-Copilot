
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.services.conversation import create_conversation
from scope_1.app.services.chat import send_message


def main():
    try:
        conversation = create_conversation(
            title="Alumnx Follow-up Test"
        )

        conversation_id = conversation["conversation_id"]

        print("Conversation ID:", conversation_id)

        question_1 = "What programs does Alumnx AI Labs offer?"

        print("\nUSER:", question_1)

        response_1 = send_message(
            conversation_id,
            question_1
        )

        print("\nASSISTANT:", response_1["answer"])

        question_2 = "Tell me more about the first program."

        print("\nUSER:", question_2)

        response_2 = send_message(
            conversation_id,
            question_2
        )

        print("\nASSISTANT:", response_2["answer"])

        print("\n========== CHAT TEST COMPLETE ==========")

    except Exception as error:
        print("\nCHAT TEST FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)


if __name__ == "__main__":
    main()
