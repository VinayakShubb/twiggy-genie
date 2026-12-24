"use client";

import Link from "next/link";
import { useChat, type ChatMessage } from "@/lib/chat";
import { formatPrice, STATUS_NAMES } from "@/lib/format";
import type { Order, Preview } from "@/lib/types";
import { DeliveryFacts } from "./DeliveryFacts";
import { DishCard } from "./DishCard";
import { OrderLines } from "./OrderLines";

/** Quick answers that make sense under an order card and under a placed order. */
const PREVIEW_REPLIES = ["Make it two", "Something less spicy", "Is it filling?"];
const ORDER_REPLIES = ["Where is my order?"];

type Props = { message: ChatMessage; isLatest: boolean };

/** One message with its cards. Only the latest one keeps its buttons, because older offers may have changed. */
export function ChatMessageView({ message, isLatest }: Props) {
  const { send, progress } = useChat();
  const canAnswer = isLatest && progress === null;
  const replies = message.preview ? PREVIEW_REPLIES : message.order ? ORDER_REPLIES : [];
  // Genie's words are plain text on the page. Only the user's are in a bubble.
  const look = message.from === "user" ? "max-w-[82%] self-end rounded-3xl bg-brand px-4 py-2.5 text-white" : "self-start leading-relaxed";

  return (
    <div className="flex flex-col gap-3">
      <p className={`whitespace-pre-line sm:max-w-xl ${look}`}>{message.text}</p>
      {message.dishes?.map((dish, index) => (
        <DishCard key={dish.id} dish={dish}>
          {/* Genie numbered these dishes, so the number is the clearest answer to send. */}
          {canAnswer && (
            <button className="button-outline text-accent" onClick={() => send(String(index + 1), dish.name)}>
              Choose
            </button>
          )}
        </DishCard>
      ))}
      {message.preview && <PreviewCard preview={message.preview} canAnswer={canAnswer} />}
      {message.order && <OrderCard order={message.order} />}
      {canAnswer && !message.preview && isYesNoQuestion(message) && (
        <div className="flex gap-2">
          <button className="chip" onClick={() => send("yes", "Yes")}>
            Yes
          </button>
          <button className="chip" onClick={() => send("no", "No")}>
            No
          </button>
        </div>
      )}
      {canAnswer && replies.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {replies.map((text) => (
            <button key={text} className="chip" onClick={() => send(text)}>
              {text}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

/** The backend words every question that needs a plain yes this way, see templates.py and steps_order.py. */
function isYesNoQuestion(message: ChatMessage): boolean {
  return message.from === "genie" && /\b(Shall I|Should I)\b/.test(message.text);
}

/** The final order. Its buttons send "yes" or "no", so Genie places the order the same way as for a typed answer. */
function PreviewCard({ preview, canAnswer }: { preview: Preview; canAnswer: boolean }) {
  const { send } = useChat();
  return (
    <div className="flex w-full max-w-xl flex-col gap-4 glass rounded-2xl p-4 sm:p-5">
      <p className="font-semibold">{preview.restaurant_name}</p>
      <OrderLines lines={preview.items} total={preview.total} />
      <DeliveryFacts etaMinutes={preview.eta_minutes} address={preview.deliver_to} warnings={preview.warnings} />
      {canAnswer && (
        <div className="flex flex-wrap gap-2">
          <button className="button flex-1 whitespace-nowrap" onClick={() => send("yes", "Place order")}>
            Place order · {formatPrice(preview.total)}
          </button>
          <button className="button-outline" onClick={() => send("no", "Not now")}>
            Not now
          </button>
        </div>
      )}
    </div>
  );
}

function OrderCard({ order }: { order: Order }) {
  return (
    <div className="flex w-full max-w-xl items-center justify-between gap-4 glass rounded-2xl p-4">
      <div>
        <p className="font-semibold">{order.restaurant_name}</p>
        <p className="text-muted">
          {STATUS_NAMES[order.status]} · {formatPrice(order.total)}
        </p>
      </div>
      <Link href={`/orders/${order.id}`} className="button-outline shrink-0">
        View order
      </Link>
    </div>
  );
}
