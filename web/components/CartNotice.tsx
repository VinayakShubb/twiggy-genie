"use client";

import { useCart } from "@/lib/cart";
import { DishCard } from "./DishCard";
import { Icon } from "./Icons";
import { QuantityButtons } from "./QuantityButtons";

/** Explains why the cart refused something, and offers a way forward. */
export function CartNotice() {
  const { notice, dismissNotice } = useCart();
  if (!notice) return null;

  return (
    <div
      role="alert"
      className="fixed inset-x-3 bottom-24 z-30 mx-auto flex max-w-lg flex-col gap-3 rounded-2xl border border-line bg-white p-4 shadow-xl md:bottom-6"
    >
      <div className="flex items-start justify-between gap-3">
        <p className="font-medium">{notice.message}</p>
        <button aria-label="Close" className="-m-2 grid size-11 shrink-0 place-items-center" onClick={dismissNotice}>
          <Icon name="close" size={20} />
        </button>
      </div>
      {notice.startNewCart && (
        <button className="button" onClick={notice.startNewCart}>
          Clear cart and add this
        </button>
      )}
      {notice.alternatives.length > 0 && <p className="text-muted">These are safe for you:</p>}
      {notice.alternatives.map((dish) => (
        <DishCard key={dish.id} dish={dish}>
          <QuantityButtons dishId={dish.id} dishName={dish.name} />
        </DishCard>
      ))}
    </div>
  );
}
