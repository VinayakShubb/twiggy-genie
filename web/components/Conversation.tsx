"use client";

import { useEffect, useRef } from "react";
import { useChat, type ChatMessage } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import { ChatMessageView } from "./ChatMessage";

/** Everything said so far. Before the first message it asks what the user wants. */
export function Conversation({ onClose }: { onClose: () => void }) {
  const { messages, progress } = useChat();
  const end = useRef<HTMLDivElement>(null);
  const isEmpty = messages.length === 0;

  // Keep the newest message in view.
  useEffect(() => {
    if (messages.length > 1) end.current?.scrollIntoView({ block: "end" });
  }, [messages, progress]);

  return (
    <>
      <div className="flex items-center justify-between gap-3">
        <h1 className="title">{isEmpty ? "Tell me what you feel like" : "Chat with Genie"}</h1>
        <button className="chip" onClick={onClose} disabled={progress !== null}>
          {isEmpty ? "Back to moods" : "Start over"}
        </button>
      </div>
      <div role="log" aria-label="Conversation" className="flex flex-1 flex-col gap-4">
        {isEmpty && (
          <p className="max-w-md text-lg">
            A dish, a budget, a mood, or how many people are eating. English, Hindi or Hinglish all work.
          </p>
        )}
        {messages.map((message, index) => (
          <div key={message.id} className="animate-[rise_.35s_both]">
            <ChatMessageView message={message} isLatest={index === messages.length - 1} />
          </div>
        ))}
        {/* The scroll margin leaves room for the message box, which floats over the page. */}
        <div ref={end} className="scroll-mb-72" />
      </div>
    </>
  );
}

/** What just happened decides Genie's face. The first rule that fits wins. */
export function getFeeling(latest: ChatMessage | undefined, isTyping: boolean): Feeling {
  if (isTyping) return "listening";
  if (!latest) return "happy";
  if (latest.isProblem || latest.order?.status === "CANCELLED") return "worried";
  if (latest.order) return "overjoyed";
  if (latest.preview) return "excited";
  if (latest.dishes) return "proud";
  return "happy";
}
