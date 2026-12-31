
"use client";

import { useEffect, useRef } from "react";
import {
  ArrowDown,
  MessageSquare,
  Plus,
  PanelLeft,
} from "lucide-react";

import { Composer } from "@/components/chat/Composer";
import { MessageList } from "@/components/chat/MessageList";
import { ResumeSection } from "@/components/resume/ResumeSection";
import { Header } from "@/components/layout/Header";
import { useChat } from "@/hooks/useChat";

export default function Page() {
  const chat = useChat();
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (box.current) {
      box.current.scrollTop = box.current.scrollHeight;
    }
  }, [chat.messages.length, chat.busy, chat.error]);

  const empty =
    chat.activeId === null &&
    !chat.busy &&
    chat.messages.length === 0;

  const starters = [
    ["Programs", "What programs does Alumnx AI Labs offer?"],
    ["FDE Accelerator", "What is the AI FDE Accelerator?"],
    [
      "Careers",
      "What career opportunities does Alumnx AI Labs discuss?",
    ],
  ];

  const blocked = chat.busy || chat.loading;

  const newChat = () => {
    chat.select(null);
  };

  return (
    <>
      <div className="grid-bg" />

      <Header
        disabled={chat.busy}
        onNewChat={newChat}
      />

      <div className="flex min-h-[calc(100dvh-3.6rem)]">

        {/* LEFT CHAT HISTORY SIDEBAR */}
        <aside className="sticky top-[3.6rem] hidden h-[calc(100dvh-3.6rem)] w-64 shrink-0 flex-col border-r border-line bg-panel/80 p-3 md:flex">

          <button
            onClick={newChat}
            disabled={blocked}
            className="mb-6 flex w-full items-center gap-3 rounded-xl border border-line bg-background px-4 py-3 text-sm font-medium transition hover:border-orange-300 hover:bg-orange-500/10 disabled:opacity-50"
          >
            <Plus size={18} />
            New chat
          </button>

          <div className="mb-3 flex items-center gap-2 px-2 text-xs font-semibold uppercase tracking-wider text-zinc-400">
            <MessageSquare size={14} />
            Chat history
          </div>

          <div className="min-h-0 flex-1 space-y-1 overflow-y-auto">

            {chat.conversations.length === 0 ? (
              <p className="px-3 py-4 text-xs text-zinc-500">
                Your conversations will appear here.
              </p>
            ) : (
              chat.conversations.map((conversation) => (
                <button
                  key={conversation.id}
                  disabled={blocked}
                  onClick={() => chat.select(conversation.id)}
                  title={conversation.title}
                  className={`flex w-full items-center gap-3 truncate rounded-lg px-3 py-3 text-left text-sm transition disabled:opacity-50 ${
                    conversation.id === chat.activeId
                      ? "border border-orange-300/30 bg-orange-500/10 text-orange-300"
                      : "text-zinc-400 hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <MessageSquare
                    size={15}
                    className="shrink-0"
                  />

                  <span className="truncate">
                    {conversation.title}
                  </span>
                </button>
              ))
            )}

          </div>

          <div className="border-t border-line pt-3">
            <p className="px-2 text-xs text-zinc-500">
              Alumnx AI Copilot
            </p>
          </div>

        </aside>

        {/* MAIN CONTENT */}
        <main className="min-w-0 flex-1">

          <section
            id="chat"
            className="mx-auto flex h-[calc(100dvh-3.6rem)] min-h-136 max-w-4xl scroll-mt-16 flex-col gap-3 px-4 py-4"
          >

            {/* MOBILE CHAT HISTORY */}
            <div className="flex gap-2 overflow-x-auto pb-1 md:hidden">

              <button
                onClick={newChat}
                disabled={blocked}
                className="flex shrink-0 items-center gap-2 rounded-full border border-orange-300/40 bg-orange-500/10 px-3 py-2 text-xs text-orange-300 disabled:opacity-50"
              >
                <Plus size={14} />
                New chat
              </button>

              {chat.conversations.map((conversation) => (
                <button
                  key={conversation.id}
                  disabled={blocked}
                  onClick={() => chat.select(conversation.id)}
                  className={`max-w-48 shrink-0 truncate rounded-full border px-3 py-2 text-xs disabled:opacity-50 ${
                    conversation.id === chat.activeId
                      ? "border-orange-300 bg-orange-500/20"
                      : "border-line"
                  }`}
                >
                  {conversation.title}
                </button>
              ))}

            </div>

            {/* CHAT AREA */}
            <div
              className={`flex min-h-0 flex-1 flex-col gap-5 ${
                empty ? "justify-center" : ""
              }`}
            >

              {empty ? (
                <div className="space-y-3 text-center">
                  <h1 className="text-4xl font-normal">
                    Hello, how can I help?
                  </h1>
                  <p className="text-sm text-white/40">
                    Ask anything about Alumnx AI Labs.
                  </p>
                </div>
              ) : (
                <div
                  ref={box}
                  className="flex-1 overflow-y-auto py-4"
                >
                  {chat.loading ? (
                    <p className="text-zinc-400">
                      Loading chat...
                    </p>
                  ) : (
                    <MessageList
                      messages={chat.messages}
                      busy={chat.busy}
                      conversationId={chat.activeId}
                    />
                  )}
                </div>
              )}

              {chat.error && (
                <p
                  role="alert"
                  className="rounded-xl border border-orange-300 p-3 text-sm text-orange-300"
                >
                  {chat.error}
                </p>
              )}

              <Composer
                disabled={blocked}
                onSend={chat.send}
              />

              {empty && (
                <div className="flex flex-wrap justify-center gap-2">
                  {starters.map(([label, question]) => (
                    <button
                      key={label}
                      disabled={blocked}
                      onClick={() => chat.send(question)}
                      className="rounded-full border border-line bg-panel px-4 py-2 text-sm transition hover:border-orange-300 disabled:opacity-50"
                    >
                      {label}
                    </button>
                  ))}
                </div>
              )}

            </div>

            <a
              href="#jobs"
              className="text-center text-sm text-orange-300"
            >
              Jobs for your resume{" "}
              <ArrowDown
                aria-hidden
                size={14}
                className="inline"
              />
            </a>

          </section>

          <ResumeSection />

        </main>

      </div>
    </>
  );
}
