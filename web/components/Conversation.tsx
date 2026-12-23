"use client";

import { useEffect, useRef, useState } from "react";
import { useChat, type ChatMessage } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import type { Mood } from "@/lib/moods";
import { CartSidebar } from "./CartPanel";
import { ChatMessageView } from "./ChatMessage";
import { Genie } from "./Genie";
import { GenieBar } from "./GenieBar";

const SUGGESTIONS = ["Make it two", "Something less spicy", "Where is my order?"];

/** The chat with Genie, next to the cart it fills. Genie's face shows how the order is going. */
export function Conversation({ mood }: { mood: Mood }) {
  const { messages, progress, send, startOver } = useChat();
  const [isTyping, setIsTyping] = useState(false);
  const end = useRef<HTMLDivElement>(null);
  const latest = messages[messages.length - 1];

  // Keep the newest message in view.
  useEffect(() => {
    if (messages.length > 1) end.current?.scrollIntoView({ block: "end" });
  }, [messages, progress]);

  return (
    <div className="page grid flex-1 grid-cols-1 gap-12 pt-2 lg:grid-cols-[minmax(0,1fr)_372px] lg:items-start">
      <section className="flex h-full min-h-[calc(100dvh-180px)] flex-col gap-4 lg:min-h-[calc(100dvh-120px)]">
        <div className="flex items-center justify-between">
          <h1 className="title">Chat with Genie</h1>
          <button className="chip" onClick={startOver} disabled={progress !== null}>
            Start over
          </button>
        </div>
        <div role="log" aria-label="Conversation" className="flex flex-1 flex-col gap-4">
          {messages.map((message, index) => (
            <div key={message.id} className="animate-[rise_.35s_both]">
              <ChatMessageView message={message} isLatest={index === messages.length - 1} />
            </div>
          ))}
          {progress && (
            <p role="status" className="animate-pulse font-medium">
              {progress}…
            </p>
          )}
          {/* The scroll margin leaves room for the message box, which floats over the page. */}
          <div ref={end} className="scroll-mb-64" />
        </div>
        <div className="sticky bottom-21 z-10 flex flex-col pb-3 md:bottom-0">
          <div className="pointer-events-none flex items-end justify-between gap-2">
            <div className="pointer-events-auto flex min-w-0 gap-2 overflow-x-auto p-1 pb-2 [scrollbar-width:none]">
              {SUGGESTIONS.map((suggestion) => (
                <button key={suggestion} className="chip" disabled={progress !== null} onClick={() => send(suggestion)}>
                  {suggestion}
                </button>
              ))}
            </div>
            {/* Genie stands on the message box, where it covers no text. */}
            <Genie
              mood={mood}
              feeling={getFeeling(latest, progress, isTyping)}
              pokes={messages.length}
              className="-mb-1.5 h-24 shrink-0 sm:h-36"
            />
          </div>
          <GenieBar placeholder="Reply to Genie" onTyping={setIsTyping} />
        </div>
      </section>
      <CartSidebar />
    </div>
  );
}

/** What just happened decides the face. The first rule that fits wins. */
function getFeeling(latest: ChatMessage, progress: string | null, isTyping: boolean): Feeling {
  if (progress) return "thinking";
  if (isTyping) return "listening";
  if (latest.isProblem || latest.order?.status === "CANCELLED") return "worried";
  if (latest.order) return "overjoyed";
  if (latest.preview) return "excited";
  if (latest.dishes) return "proud";
  return "happy";
}
