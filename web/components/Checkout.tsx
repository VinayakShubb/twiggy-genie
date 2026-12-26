"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { ApiError, callApi, getErrorMessage } from "@/lib/api";
import { useCart } from "@/lib/cart";
import { formatPrice } from "@/lib/format";
import type { Order, Preview } from "@/lib/types";
import { DeliveryFacts } from "./DeliveryFacts";
import { OrderLines } from "./OrderLines";

/** These mean the preview is out of date, so the user must see a new one before saying yes. */
const OUTDATED_CODES = ["CONFIRMATION_EXPIRED", "CART_CHANGED", "CONFIRMATION_INVALID"];

/** Shows the final order and places it only after the user agrees. Large orders ask twice. */
export function Checkout() {
  const router = useRouter();
  const { reload } = useCart();
  const dialog = useRef<HTMLDialogElement>(null);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [saidYesOnce, setSaidYesOnce] = useState(false);
  const [problem, setProblem] = useState("");
  const [isWorking, setIsWorking] = useState(false);

  /** Ask the backend for the final total. Its confirmation id is needed to place the order. */
  async function review() {
    setIsWorking(true);
    setProblem("");
    setSaidYesOnce(false);
    try {
      setPreview(await callApi<Preview>("/api/orders/preview", "POST"));
      if (!dialog.current?.open) dialog.current?.showModal();
    } catch (error) {
      setProblem(getErrorMessage(error));
    }
    setIsWorking(false);
  }

  async function placeOrder(confirmed: Preview) {
    setIsWorking(true);
    try {
      const order = await callApi<Order>("/api/orders", "POST", {
        confirmation_id: confirmed.confirmation_id,
        high_value_confirmed: saidYesOnce,
      });
      dialog.current?.close();
      router.push(`/orders/${order.id}`);
      await reload();
    } catch (error) {
      if (error instanceof ApiError && error.code === "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION") {
        // The backend refuses the first yes for a large order, so that no page or assistant can skip the second one.
        setSaidYesOnce(true);
        setIsWorking(false);
        return;
      }
      const isOutdated = error instanceof ApiError && OUTDATED_CODES.includes(error.code);
      if (isOutdated) {
        await reload();
        await review();
      }
      setProblem(isOutdated ? "Something changed, so please check the order again." : getErrorMessage(error));
      setIsWorking(false);
    }
  }

  return (
    <>
      <button className="button w-full" onClick={review} disabled={isWorking}>
        Review order
      </button>
      {!preview && problem && <p role="alert">{problem}</p>}
      <dialog
        ref={dialog}
        aria-label="Confirm your order"
        className="m-auto w-[min(440px,calc(100%-24px))] rounded-3xl border border-line bg-card p-6 text-ink backdrop:bg-black/70"
      >
        {preview && (
          <div className="flex flex-col gap-4">
            <h2 className="text-2xl font-bold tracking-tight">Place this order?</h2>
            <p className="font-semibold">{preview.restaurant_name}</p>
            <OrderLines lines={preview.items} total={preview.total} />
            <DeliveryFacts etaMinutes={preview.eta_minutes} address={preview.deliver_to} warnings={preview.warnings} />
            {saidYesOnce && (
              <p role="alert" className="rounded-xl bg-notice px-3.5 py-2.5 font-medium">
                This is a large order. Press the button once more to place it.
              </p>
            )}
            {problem && <p role="alert">{problem}</p>}
            <button className="button" onClick={() => placeOrder(preview)} disabled={isWorking}>
              {saidYesOnce ? "Yes, place" : "Place order"} · {formatPrice(preview.total)}
            </button>
            <button className="button-outline" onClick={() => dialog.current?.close()}>
              Go back
            </button>
          </div>
        )}
      </dialog>
    </>
  );
}
