"use client";

import { useEffect, useRef } from "react";
import { CartSidebar } from "@/components/CartPanel";
import { ChatMessageView } from "@/components/ChatMessage";
import { GenieBar } from "@/components/GenieBar";
import { useChat } from "@/lib/chat";

const SUGGESTIONS = ["Show me something spicy under ₹300", "Make it two", "Where is my order?"];

/** The conversation with Genie, next to the cart it fills. */
export default function GeniePage() {
  const { messages, progress, send } = useChat();
  const end = useRef<HTMLDivElement>(null);

  // Keep the newest message in view.
  useEffect(() => {
    if (messages.length > 1) end.current?.scrollIntoView({ block: "end" });
  }, [messages, progress]);

  return (
    <div className="page grid flex-1 grid-cols-1 gap-12 pt-6 lg:grid-cols-[minmax(0,1fr)_372px] lg:items-start">
      <section className="flex h-full min-h-[calc(100dvh-220px)] flex-col gap-5 lg:min-h-[calc(100dvh-140px)]">
        <h1 className="title">Ask Genie</h1>
        <div role="log" aria-label="Conversation" className="flex flex-1 flex-col gap-4">
          {messages.map((message, index) => (
            <ChatMessageView key={message.id} message={message} isLatest={index === messages.length - 1} />
          ))}
          {progress && (
            <p role="status" className="animate-pulse text-muted">
              {progress}…
            </p>
          )}
          {/* The scroll margin leaves room for the message box, which floats over the page. */}
          <div ref={end} className="scroll-mb-56" />
        </div>
        <div className="sticky bottom-19 flex flex-col gap-2 bg-white pt-2 pb-3 md:bottom-0">
          <div className="flex gap-2 overflow-x-auto p-1">
            {SUGGESTIONS.map((suggestion) => (
              <button key={suggestion} className="chip" disabled={progress !== null} onClick={() => send(suggestion)}>
                {suggestion}
              </button>
            ))}
          </div>
          <GenieBar placeholder="What would you like?" />
        </div>
      </section>
      <CartSidebar />
    </div>
  );
}
