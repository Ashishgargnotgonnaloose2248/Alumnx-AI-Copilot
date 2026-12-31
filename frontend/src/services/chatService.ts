
import type { ChatResponse, History } from "@/types/chat";
import { request } from "./api";

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export async function createConversation(title: string): Promise<number> {
  const data = await request<{
    id?: number;
    conversation_id?: number;
  }>("/conversations", { title });

  const id = data.conversation_id ?? data.id;

  if (typeof id !== "number") {
    throw new Error("Create conversation returned no ID.");
  }

  return id;
}

export const sendMessage = (
  conversation_id: number,
  message: string
) =>
  request<ChatResponse>("/chat", {
    conversation_id,
    message
  });

export async function getHistory(id: number) {
  const history = await request<History>(`/conversations/${id}`);

  return {
    conversation_id: history.conversation_id,
    messages: history.messages.map((message) => ({
      id: message.message_id,
      role: message.role,
      content: message.content
    }))
  };
}

export async function evaluateSentiment(
  conversationId: number,
  messageId: number
): Promise<void> {
  const response = await fetch(
    `${API_BASE}/api/scope-3/sentiment/evaluate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        conversation_id: conversationId,
        message_id: messageId
      })
    }
  );

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new Error(
      data?.detail || `Sentiment evaluation failed (${response.status}).`
    );
  }
}
