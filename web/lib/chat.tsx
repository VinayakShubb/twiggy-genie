"use client";

import { createContext, useCallback, useContext, useMemo, useRef, useState } from "react";
import { getErrorMessage, sendRequest, type Heard } from "./api";
import { useCart } from "./cart";
import { readEvents, type StreamEvent } from "./sse";
import type { Speech } from "./sound";
import { finishStep, startStep, type ToolAnswer, type ToolCall, type ToolStep } from "./toolSteps";
import type { Cart, DishSummary, Order, Preview } from "./types";
import { getSavedWeather } from "./weather";

/** One bubble in the chat, with the cards that belong to it. */
export type ChatMessage = {
  id: number;
  from: "user" | "genie";
  text: string;
  dishes?: DishSummary[];
  preview?: Preview;
  order?: Order;
  /** The tools Genie used for this answer. */
  steps?: ToolStep[];
  /** Something went wrong, so Genie looks worried. */
  isProblem?: boolean;
};

type Cards = Pick<ChatMessage, "dishes" | "preview" | "order" | "steps">;

/** What the server needs to know to answer aloud, see VoiceTurn in schemas.py. */
type VoiceTurn = {
  last_language: Speech["language"];
  spoken_language: Heard["language"];
  original_words: string | null;
};
type TakeOver = (text: string, shownAs?: string) => void;

type Chat = {
  messages: ChatMessage[];
  /** What Genie is doing right now, or null when it is waiting for the user. */
  progress: string | null;
  /** The tools used so far for the answer that is still coming. */
  steps: ToolStep[];
  /** Send a message. `shownAs` is what the bubble says when a button sends something shorter. */
  send: (text: string, shownAs?: string) => Promise<void>;
  /** Send a message from the voice agent. The spoken answer comes before the promise ends. */
  sendSpoken: (text: string, shownAs: string | undefined, voice: VoiceTurn, onSpeech: (speech: Speech) => void) => Promise<void>;
  /** While the voice agent is open, it gets every tapped button, so that those answers are spoken too. */
  setTakeOver: (takeOver: TakeOver | null) => void;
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

// The server ends a stuck answer after 45 seconds. This covers a connection that goes quiet without closing.
const MAX_QUIET_SECONDS = 60;
const NO_ANSWER_TEXT = "Genie took too long to answer. Please check your cart and orders, then try again.";

/** Keeps the conversation while the user moves between screens. A page reload starts a new one. */
export function ChatProvider({ children }: { children: React.ReactNode }) {
  const { showCart, reload } = useCart();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [progress, setProgress] = useState<string | null>(null);
  const [steps, setSteps] = useState<ToolStep[]>([]);
  const [threadId, setThreadId] = useState(() => crypto.randomUUID());
  // A ref changes at once, so a double tap can't send twice.
  const isSending = useRef(false);
  const takeOver = useRef<TakeOver | null>(null);

  const addMessage = useCallback((message: Omit<ChatMessage, "id">) => {
    setMessages((earlier) => [...earlier, { ...message, id: earlier.length }]);
  }, []);

  /** Show one event. Cards arrive before the sentence they belong to, so they are collected first. */
  const handleEvent = useCallback(
    ({ name, details }: StreamEvent, cards: Cards) => {
      if (name === "tool_call") {
        const call = details as ToolCall;
        setProgress(PROGRESS_TEXTS[call.name] ?? "Thinking");
        cards.steps = [...(cards.steps ?? []), startStep(call)];
        setSteps(cards.steps);
      }
      if (name === "tool_result") {
        const answer = details as ToolAnswer;
        cards.steps = cards.steps?.map((step) => (step.id === answer.id ? finishStep(step, answer) : step));
        setSteps(cards.steps ?? []);
      }
      if (name === "cart") showCart(details as Cart);
      if (name === "options") cards.dishes = (details as { dishes: DishSummary[] }).dishes;
      if (name === "preview") cards.preview = details as Preview;
      if (name === "order") cards.order = details as Order;
      if (name === "message") {
        let { text } = details as { text: string };
        if (cards.dishes) text = removeListedDishes(text);
        if (cards.preview) text = removeOrderDetails(text, cards.preview);
        addMessage({ from: "genie", text, ...cards });
      }
      if (name === "error") addMessage({ from: "genie", text: (details as { message: string }).message, isProblem: true });
    },
    [addMessage, showCart],
  );

  const sendNow = useCallback(
    async (text: string, shownAs = text, voice?: VoiceTurn, onSpeech?: (speech: Speech) => void) => {
      if (isSending.current) return;
      isSending.current = true;
      addMessage({ from: "user", text: shownAs });
      setProgress("Thinking");
      const connection = new AbortController();
      const stopWaiting = () => connection.abort();
      let quietTimer = setTimeout(stopWaiting, MAX_QUIET_SECONDS * 1000);
      let isAnswered = false;
      const request = { thread_id: threadId, message: text, voice, weather: getSavedWeather() };
      try {
        const response = await sendRequest("/api/chat", "POST", request, connection.signal);
        const cards: Cards = {};
        for await (const event of readEvents(response)) {
          clearTimeout(quietTimer);
          quietTimer = setTimeout(stopWaiting, MAX_QUIET_SECONDS * 1000);
          if (event.name === "message" || event.name === "error") isAnswered = true;
          handleEvent(event, cards);
          if (event.name === "speech") onSpeech?.(event.details as Speech);
        }
        // The connection can also close early, for example when the server restarts.
        if (!isAnswered) addMessage({ from: "genie", text: NO_ANSWER_TEXT, isProblem: true });
        // Placing an order empties the cart on the server.
        if (cards.order) await reload();
      } catch (error) {
        // After an answer, a lost connection changes nothing for the user.
        const reason = connection.signal.aborted ? NO_ANSWER_TEXT : getErrorMessage(error);
        if (!isAnswered) addMessage({ from: "genie", text: reason, isProblem: true });
      } finally {
        clearTimeout(quietTimer);
        isSending.current = false;
        setProgress(null);
        setSteps([]);
      }
    },
    [addMessage, handleEvent, reload, threadId],
  );

  const send = useCallback(
    async (text: string, shownAs?: string) => {
      if (takeOver.current) takeOver.current(text, shownAs);
      else await sendNow(text, shownAs);
    },
    [sendNow],
  );

  const setTakeOver = useCallback((next: TakeOver | null) => {
    takeOver.current = next;
  }, []);

  const startOver = useCallback(() => {
    // An answer that is still arriving belongs to the old conversation.
    if (isSending.current) return;
    setMessages([]);
    setThreadId(crypto.randomUUID());
  }, []);

  const value = useMemo(
    () => ({ messages, progress, steps, send, sendSpoken: sendNow, setTakeOver, startOver }),
    [messages, progress, steps, send, sendNow, setTakeOver, startOver],
  );
  return <ChatContext value={value}>{children}</ChatContext>;
}

export function useChat(): Chat {
  const value = useContext(ChatContext);
  if (!value) throw new Error("useChat needs a ChatProvider above it.");
  return value;
}
