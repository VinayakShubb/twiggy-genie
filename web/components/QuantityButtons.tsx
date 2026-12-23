"use client";

import { useCart } from "@/lib/cart";

type Props = { dishId: string; dishName: string; raised?: boolean };

/** "Add" for a new dish, and minus and plus once it is in the cart. */
export function QuantityButtons({ dishId, dishName, raised = false }: Props) {
  const { getQuantity, addDish, changeQuantity, isBusy } = useCart();
  const quantity = getQuantity(dishId);
  const look = `h-11 rounded-xl border border-edge bg-white font-bold text-brand ${raised ? "shadow-md" : ""}`;

  if (quantity === 0) {
    return (
      <button
        className={`${look} w-28 hover:bg-brand-soft disabled:opacity-60`}
        disabled={isBusy}
        aria-label={`Add ${dishName}`}
        onClick={() => addDish(dishId)}
      >
        Add
      </button>
    );
  }
  return (
    <span className={`${look} inline-flex items-center`}>
      <button
        className="h-full w-10 text-xl disabled:opacity-60"
        disabled={isBusy}
        aria-label={`One less ${dishName}`}
        onClick={() => changeQuantity(dishId, quantity - 1)}
      >
        −
      </button>
      <span className="min-w-6 text-center" aria-label={`${quantity} in cart`}>
        {quantity}
      </span>
      <button
        className="h-full w-10 text-xl disabled:opacity-60"
        disabled={isBusy}
        aria-label={`One more ${dishName}`}
        onClick={() => changeQuantity(dishId, quantity + 1)}
      >
        +
      </button>
    </span>
  );
}
