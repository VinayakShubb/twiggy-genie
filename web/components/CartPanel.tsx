"use client";

import Link from "next/link";
import { useCart } from "@/lib/cart";
import { formatPrice } from "@/lib/format";
import { useSession } from "@/lib/session";
import { Checkout } from "./Checkout";
import { DeliveryFacts } from "./DeliveryFacts";
import { QuantityButtons } from "./QuantityButtons";

/** The cart. It sits beside the menu and the chat on a laptop, and has its own screen on a phone. */
export function CartPanel() {
  const { cart } = useCart();
  const { session } = useSession();
  const address = session.status === "logged-in" ? (session.me.profile?.address_text ?? "") : "";

  if (cart.items.length === 0) {
    return (
      <div className="flex flex-col gap-3">
        <h2 className="text-xl font-semibold">Your cart is empty</h2>
        <p className="text-muted">Add a dish from a menu, or tell Genie what you want.</p>
        <Link href="/restaurants" className="button-outline">
          Browse restaurants
        </Link>
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-4">
      <div>
        <p className="text-[15px] text-muted">Your order from</p>
        <h2 className="text-xl font-semibold">{cart.restaurant_name}</h2>
      </div>
      <ul className="flex flex-col gap-4">
        {cart.items.map((line) => (
          <li key={line.dish_id} className="flex flex-col items-start gap-1.5">
            <div className="flex w-full justify-between gap-3">
              <span className="font-medium">{line.name}</span>
              <strong>{formatPrice(line.line_total)}</strong>
            </div>
            <QuantityButtons dishId={line.dish_id} dishName={line.name} />
          </li>
        ))}
      </ul>
      <div className="flex justify-between border-t border-line pt-4 text-xl font-bold">
        <span>Total</span>
        <span>{formatPrice(cart.subtotal)}</span>
      </div>
      <DeliveryFacts etaMinutes={cart.eta_minutes} address={address} warnings={cart.warnings} />
      <Checkout />
    </div>
  );
}

/** The cart in a box that stays in view while the page scrolls. A long cart scrolls by itself. Laptop only. */
export function CartSidebar() {
  return (
    <aside aria-label="Cart" className="sticky top-24 hidden max-h-[calc(100dvh-7.5rem)] self-start overflow-y-auto glass rounded-3xl p-5 [scrollbar-width:thin] lg:block">
      <CartPanel />
    </aside>
  );
}
