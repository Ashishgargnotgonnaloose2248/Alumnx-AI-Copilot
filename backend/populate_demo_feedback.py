from sqlalchemy import text
from scope_1.app.database.connection import SessionLocal
from scope_3.app.services.feedback_service import submit_feedback
from scope_3.app.services.sentiment_service import evaluate_and_save_sentiment

demo_feedback = [
    (1, "happy", 1, "DEMO: The answer was clear and helpful."),
    (2, "happy", 3, "DEMO: Relevant information about the programs."),
    (3, "neutral", 2, "DEMO: The answer was okay, but could be more detailed."),
    (4, "not_happy", 1, "DEMO: The response did not fully answer my question."),
    (5, "not_happy", 4, "DEMO: I expected a more complete explanation."),
    (6, "happy", 3, "DEMO: Found the information useful."),
    (1, "neutral", 5, "DEMO: Response time was acceptable."),
    (2, "not_happy", 6, "DEMO: Job recommendations could be more relevant."),
    (3, "happy", 4, "DEMO: The explanation covered what I needed."),
    (4, "neutral", 7, "DEMO: Average overall experience."),
]

print("\n===== INSERTING DEMO HUMAN FEEDBACK =====")

for conversation_id, feedback_type, category_id, comments in demo_feedback:
    db = SessionLocal()
    try:
        result = submit_feedback(
            db,
            {
                "conversation_id": conversation_id,
                "message_id": None,
                "feedback_type": feedback_type,
                "category_id": category_id,
                "comments": comments,
            }
        )
        print(f"Saved feedback #{result['feedback_id']}: {feedback_type}")
    except Exception as error:
        print(f"Feedback failed for conversation {conversation_id}: {error}")
    finally:
        db.close()

print("\n===== RUNNING REAL AI SENTIMENT EVALUATIONS =====")

message_ids = [1, 14, 30, 32, 41, 45]

for message_id in message_ids:
    db = SessionLocal()
    try:
        message = db.execute(
            text("""
                SELECT id, conversation_id, content
                FROM chat_messages
                WHERE id = :message_id AND role = 'user'
            """),
            {"message_id": message_id}
        ).mappings().first()

        if not message:
            print(f"Message {message_id} not found. Skipping.")
            continue

        existing = db.execute(
            text("""
                SELECT id
                FROM conversation_sentiment
                WHERE message_id = :message_id
                LIMIT 1
            """),
            {"message_id": message_id}
        ).first()

        if existing:
            print(f"Message {message_id} already evaluated. Skipping.")
            continue

        result = evaluate_and_save_sentiment(
            text_content=message["content"],
            conversation_id=message["conversation_id"],
            message_id=message["id"],
        )

        print(
            f"Message {message_id}: {result['sentiment']} "
            f"(confidence: {result['confidence']})"
        )

    except Exception as error:
        print(f"AI evaluation failed for message {message_id}: {error}")
    finally:
        db.close()

print("\n===== FINAL DASHBOARD COUNTS =====")

db = SessionLocal()
try:
    for table in ["user_feedback", "conversation_sentiment"]:
        result = db.execute(
            text(f"SELECT source, COUNT(*) AS total FROM {table} GROUP BY source")
        ).mappings()
        print(f"\n{table}:")
        for row in result:
            print(dict(row))
finally:
    db.close()

print("\nDemo data population finished.")
