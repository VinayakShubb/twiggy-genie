"use client";

import { createContext, useCallback, useContext, useMemo, useRef, useState } from "react";
import { getErrorMessage, sendRequest } from "./api";
import { useCart } from "./cart";
import { readEvents, type StreamEvent } from "./sse";
import { speak, stopSpeaking } from "./voice";
import type { Cart, DishSummary, Order, Preview } from "./types";

/** One bubble in the chat, with the cards that belong to it. */
export type ChatMessage = {
  id: number;
  from: "user" | "genie";
  text: string;
  dishes?: DishSummary[];
  preview?: Preview;
  order?: Order;
  /** Something went wrong, so Genie looks worried. */
  isProblem?: boolean;
};

type Cards = Pick<ChatMessage, "dishes" | "preview" | "order">;

type Chat = {
  messages: ChatMessage[];
  /** What Genie is doing right now, or null when it is waiting for the user. */
  progress: string | null;
  /** Send a message. `shownAs` is what the bubble says when a button sends something shorter. */
  send: (text: string, shownAs?: string) => Promise<void>;
  /** Send what the user said, and read the answer aloud. */
  sendSpoken: (text: string) => Promise<void>;
  /** Forget this conversation. */
  startOver: () => void;
};

const PROGRESS_TEXTS: Record<string, string> = {
  search_restaurants: "Looking for dishes",
  get_menu: "Reading the menu",
  add_to_cart: "Checking it's safe for you",
  update_cart_item: "Updating your cart",
  preview_order: "Working out the total",
  place_order: "Placing your order",
  track_order: "Checking your order",
  cancel_order: "Cancelling your order",
};

const ChatContext = createContext<Chat | null>(null);

/** Genie's text lists the dishes too. The cards already show them, so the numbered lines are left out. */
function removeListedDishes(text: string): string {
  return text
    .split("\n")
    .filter((line) => !/^\d+\. /.test(line))
    .join("\n");
}

/** The order card already shows the dishes, total and time, so only Genie's own words and the question are kept. */
function removeOrderDetails(text: string, preview: Preview): string {
  return text.replace(preview.confirm_prompt, "Shall I place it?");
}

/** Keeps the conversation while the user moves between screens. A page reload starts a new one. */
export function ChatProvider({ children }: { children: React.ReactNode }) {
  const { showCart, reload } = useCart();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [progress, setProgress] = useState<string | null>(null);
  const [threadId, setThreadId] = useState(() => crypto.randomUUID());
  // A ref changes at once, so a double tap can't send twice.
  const isSending = useRef(false);
  const isSpoken = useRef(false);

  const addMessage = useCallback((message: Omit<ChatMessage, "id">) => {
    setMessages((earlier) => [...earlier, { ...message, id: earlier.length }]);
  }, []);

  /** Show one event. Cards arrive before the sentence they belong to, so they are collected first. */
  const handleEvent = useCallback(
    ({ name, details }: StreamEvent, cards: Cards) => {
      if (name === "tool_call") setProgress(PROGRESS_TEXTS[(details as { name: string }).name] ?? "Thinking");
      if (name === "cart") showCart(details as Cart);
      if (name === "options") cards.dishes = (details as { dishes: DishSummary[] }).dishes;
      if (name === "preview") cards.preview = details as Preview;
      if (name === "order") cards.order = details as Order;
      if (name === "message") {
        let { text } = details as { text: string };
        // The full sentence is read out, with the total, because a listener may not look at the card.
        if (isSpoken.current) speak(text);
        if (cards.dishes) text = removeListedDishes(text);
        if (cards.preview) text = removeOrderDetails(text, cards.preview);
        addMessage({ from: "genie", text, ...cards });
      }
      if (name === "error") addMessage({ from: "genie", text: (details as { message: string }).message, isProblem: true });
    },
    [addMessage, showCart],
  );

  const send = useCallback(
    async (text: string, shownAs = text) => {
      if (isSending.current) return;
      isSending.current = true;
      stopSpeaking();
      addMessage({ from: "user", text: shownAs });
      setProgress("Thinking");
      try {
        const response = await sendRequest("/api/chat", "POST", { thread_id: threadId, message: text });
        const cards: Cards = {};
        for await (const event of readEvents(response)) handleEvent(event, cards);
        // Placing an order empties the cart on the server.
        if (cards.order) await reload();
      } catch (error) {
        addMessage({ from: "genie", text: getErrorMessage(error), isProblem: true });
      } finally {
        isSending.current = false;
        setProgress(null);
      }
    },
    [addMessage, handleEvent, reload, threadId],
  );

  const sendSpoken = useCallback(
    async (text: string) => {
      isSpoken.current = true;
      await send(text);
      isSpoken.current = false;
    },
    [send],
  );

  const startOver = useCallback(() => {
    // An answer that is still arriving belongs to the old conversation.
    if (isSending.current) return;
    stopSpeaking();
    setMessages([]);
    setThreadId(crypto.randomUUID());
  }, []);

  const value = useMemo(
    () => ({ messages, progress, send, sendSpoken, startOver }),
    [messages, progress, send, sendSpoken, startOver],
  );
  return <ChatContext value={value}>{children}</ChatContext>;
}

export function useChat(): Chat {
  const value = useContext(ChatContext);
  if (!value) throw new Error("useChat needs a ChatProvider above it.");
  return value;
}
