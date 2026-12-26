"use client";

import { useChat, type ChatMessage } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import { ChatMessageView } from "./ChatMessage";
import { ToolStepList } from "./ToolSteps";

/** Everything said so far. */
export function Conversation() {
  const { messages, progress, steps } = useChat();

  return (
    <>
      <h1 className="sr-only">Chat with Genie</h1>
      <div role="log" aria-label="Conversation" className="flex flex-1 flex-col gap-6">
        {messages.map((message, index) => (
          <div key={message.id} className="animate-[rise_.35s_both]">
            <ChatMessageView
              message={message}
              isLatest={index === messages.length - 1}
              isNewestOfOrder={!messages.slice(index + 1).some((later) => later.order?.id === message.order?.id)}
            />
          </div>
        ))}
        {progress !== null && steps.length > 0 && <ToolStepList steps={steps} />}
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
