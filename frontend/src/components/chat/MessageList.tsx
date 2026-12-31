
"use client";

import { useState } from "react";
import { Copy } from "lucide-react";
import Markdown from "react-markdown";
import type { Message } from "@/types/chat";
import {
  submitFeedback,
  type FeedbackType
} from "@/services/feedbackService";

type Props = {
  messages: Message[];
  busy: boolean;
  conversationId: number | null;
};

const feedbackOptions: {
  value: FeedbackType;
  label: string;
  emoji: string;
}[] = [
  { value: "happy", label: "Happy", emoji: "😊" },
  { value: "neutral", label: "Neutral", emoji: "😐" },
  { value: "not_happy", label: "Not happy", emoji: "😞" }
];

export function MessageList({
  messages,
  busy,
  conversationId
}: Props) {
  const [submitted, setSubmitted] = useState<Record<number, FeedbackType>>({});
  const [pending, setPending] = useState<number | null>(null);
  const [feedbackError, setFeedbackError] = useState<string | null>(null);

  async function handleFeedback(
    messageId: number,
    feedbackType: FeedbackType
  ) {
    if (conversationId === null || pending !== null || submitted[messageId]) {
      return;
    }

    setPending(messageId);
    setFeedbackError(null);

    try {
      await submitFeedback(
        conversationId,
        messageId,
        feedbackType
      );

      setSubmitted((current) => ({
        ...current,
        [messageId]: feedbackType
      }));
    } catch (error) {
      setFeedbackError((error as Error).message);
    } finally {
      setPending(null);
    }
  }

  return (
    <div className="space-y-6" aria-live="polite">
      {messages.map((message, index) =>
        message.role === "user" ? (
          <div
            key={message.id ?? `user-${index}`}
            className="ml-auto w-fit max-w-[80%] whitespace-pre-wrap wrap-break-words rounded-3xl bg-raise px-5 py-2.5"
          >
            {message.content}
          </div>
        ) : (
          <div key={message.id ?? `assistant-${index}`}>
            <div className="answer wrap-break-words">
              <Markdown>{message.content}</Markdown>
            </div>

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <button
                onClick={() =>
                  navigator.clipboard?.writeText(message.content)
                }
                aria-label="Copy answer"
                title="Copy answer"
                className="mr-2 text-zinc-500 hover:text-white"
              >
                <Copy aria-hidden size={16} />
              </button>

              {message.id !== undefined && conversationId !== null &&  !submitted[message.id] && (
                <>
                  {feedbackOptions.map((option) => {
                    const isSelected =
                      submitted[message.id!] === option.value;

                    return (
                      <button
                        key={option.value}
                        type="button"
                        disabled={
                          submitted[message.id!] !== undefined ||
                          pending !== null
                        }
                        onClick={() =>
                          handleFeedback(message.id!, option.value)
                        }
                        className={`rounded-full border px-3 py-1.5 text-xs transition ${
                          isSelected
                            ? "border-brand bg-brand/15 text-brand"
                            : "border-line text-zinc-400 hover:border-brand hover:text-white"
                        } disabled:cursor-not-allowed disabled:opacity-60`}
                      >
                        {option.emoji} {option.label}
                      </button>
                    );
                  })}
                </>
              )}
            </div>

            {pending === message.id && (
              <p className="mt-2 text-xs text-zinc-500">
                Submitting feedback…
              </p>
            )}
          </div>
        )
      )}

      {feedbackError && (
        <p className="text-xs text-red-400">{feedbackError}</p>
      )}

      {busy && (
        <p className="animate-pulse text-sm text-zinc-400">
          Thinking…
        </p>
      )}
    </div>
  );
}
