
"use client";

import { useEffect, useState } from "react";
import * as api from "@/services/chatService";
import type { Conversation, Message } from "@/types/chat";

const KEY = "alumnx.conversations";

export function useChat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [threads, setThreads] = useState<Record<number, Message[]>>({});
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    try {
      setConversations(
        JSON.parse(localStorage.getItem(KEY) ?? "[]")
      );
    } catch {
      setConversations([]);
    }
  }, []);

  const put = (
    id: number,
    update: (messages: Message[]) => Message[]
  ) => {
    setThreads((current) => ({
      ...current,
      [id]: update(current[id] ?? [])
    }));
  };

  async function select(id: number | null) {
    if (busy) return;

    setActiveId(id);
    setError(null);

    if (id === null) return;

    setLoading(true);

    try {
      const history = await api.getHistory(id);
      put(id, () => history.messages);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  async function send(text: string): Promise<boolean> {
    if (busy || loading) return false;

    setBusy(true);
    setError(null);

    let id = activeId;
    const before = id === null ? [] : threads[id] ?? [];

    try {
      if (id === null) {
        const title = text.slice(0, 60);
        const newId = await api.createConversation(title);

        id = newId;
        setActiveId(newId);

        setConversations((list) => {
          const next = [
            { id: newId, title },
            ...list.filter((conversation) => conversation.id !== newId)
          ];

          try {
            localStorage.setItem(KEY, JSON.stringify(next));
          } catch {
            // Conversation remains available in the current session.
          }

          return next;
        });
      }

      put(id, (messages) => [
        ...messages,
        { role: "user", content: text }
      ]);

      const response = await api.sendMessage(id, text);

      put(id, (messages) => {
        const updated = [...messages];

        let pendingUserIndex = -1;
        for (let index = updated.length - 1; index >= 0; index--) {
          if (
            updated[index].role === "user" &&
            updated[index].id === undefined
          ) {
            pendingUserIndex = index;
            break;
          }
        }

        if (pendingUserIndex !== -1) {
          updated[pendingUserIndex] = {
            ...updated[pendingUserIndex],
            id: response.user_message_id
          };
        }

        updated.push({
          id: response.assistant_message_id,
          role: "assistant",
          content: response.answer
        });

        return updated;
      });

      // Sentiment is evaluated independently; it must not delay the chat.
      void api.evaluateSentiment(
        id,
        response.user_message_id
      ).catch((sentimentError) => {
        console.warn("Automatic sentiment evaluation failed:", sentimentError);
      });

      return true;
    } catch (e) {
      if (id !== null) {
        put(id, () => before);
      }

      setError((e as Error).message);
      return false;
    } finally {
      setBusy(false);
    }
  }

  return {
    conversations,
    activeId,
    messages: activeId === null ? [] : threads[activeId] ?? [],
    busy,
    loading,
    error,
    select,
    send
  };
}
