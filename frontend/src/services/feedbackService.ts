
const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export type FeedbackType = "happy" | "neutral" | "not_happy";

export async function submitFeedback(
  conversationId: number,
  messageId: number,
  feedbackType: FeedbackType
): Promise<void> {
  const response = await fetch(
    `${API_BASE}/api/scope-3/feedback/`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        conversation_id: conversationId,
        message_id: messageId,
        feedback_type: feedbackType
      })
    }
  );

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new Error(
      data?.detail || `Feedback submission failed (${response.status}).`
    );
  }
}
