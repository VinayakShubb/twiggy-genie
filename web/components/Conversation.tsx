"use client";

import { useEffect, useRef } from "react";
import { useChat, type ChatMessage } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import { ChatMessageView } from "./ChatMessage";

/** Everything said so far. */
export function Conversation() {
  const { messages, progress } = useChat();
  const end = useRef<HTMLDivElement>(null);

  // Keep the newest message in view.
  useEffect(() => {
    if (messages.length > 1) end.current?.scrollIntoView({ block: "end" });
  }, [messages, progress]);

  return (
    <>
      <h1 className="sr-only">Chat with Genie</h1>
      <div role="log" aria-label="Conversation" className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 pb-2">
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
