"use client";

import { useChat, type ChatMessage } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import { ChatMessageView } from "./ChatMessage";

/** Everything said so far. */
export function Conversation() {
  const { messages } = useChat();

  return (
    <>
      <h1 className="sr-only">Chat with Genie</h1>
      <div role="log" aria-label="Conversation" className="flex flex-1 flex-col gap-6">
        {messages.map((message, index) => (
          <div key={message.id} className="animate-[rise_.35s_both]">
            <ChatMessageView message={message} isLatest={index === messages.length - 1} />
          </div>
        ))}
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
