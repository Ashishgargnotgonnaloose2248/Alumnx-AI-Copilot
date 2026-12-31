
from scope_1.app.services.conversation import (
    save_message,
    get_conversation_history
)

from scope_1.app.services.retrieval import (
    retrieve_relevant_chunks
)

from scope_1.app.services.answer_generation import (
    generate_grounded_answer
)


def send_message(conversation_id, question):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    conversation_history = get_conversation_history(
        conversation_id,
        limit=20
    )

    user_message = save_message(
        conversation_id,
        "user",
        question
    )

    retrieval_context = []

    for message in conversation_history[-6:]:
        retrieval_context.append(
            f"{message['role']}: {message['content']}"
        )

    retrieval_context.append(
        f"user: {question}"
    )

    retrieval_query = "\n".join(retrieval_context)

    retrieved_chunks = retrieve_relevant_chunks(
        retrieval_query,
        top_k=5,
        conversation_id=conversation_id
    )

    answer = generate_grounded_answer(
        question=question,
        retrieved_chunks=retrieved_chunks,
        conversation_history=conversation_history,
        conversation_id=conversation_id
    )

    assistant_message = save_message(
        conversation_id,
        "assistant",
        answer
    )

    return {
        "conversation_id": conversation_id,
        "question": question,
        "answer": answer,
        "user_message_id": user_message["message_id"],
        "assistant_message_id": assistant_message["message_id"]
    }
