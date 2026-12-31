
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from scope_1.app.services.conversation import (
    create_conversation,
    save_message,
    get_conversation_history
)


def main():
    try:
        print("Creating a new conversation...")

        conversation = create_conversation(
            title="Scope 1 Test Conversation"
        )

        conversation_id = conversation["conversation_id"]

        print("Conversation created!")
        print("Conversation ID:", conversation_id)

        print("\nSaving messages...")

        save_message(
            conversation_id,
            "user",
            "What programs does Alumnx AI Labs offer?"
        )

        save_message(
            conversation_id,
            "assistant",
            "Alumnx AI Labs offers the AI FDE Accelerator "
            "and Personalised AI Mentorship."
        )

        save_message(
            conversation_id,
            "user",
            "Tell me more about the first program."
        )

        print("Messages saved successfully!")

        print("\nRetrieving conversation history...")

        history = get_conversation_history(conversation_id)

        print("\n========== CONVERSATION HISTORY ==========")

        for message in history:
            print(f"\n{message['role'].upper()}:")
            print(message["content"])

        print("\n========== TEST COMPLETE ==========")

    except Exception as error:
        print("\nCONVERSATION TEST FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", error)


if __name__ == "__main__":
    main()
