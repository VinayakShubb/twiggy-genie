"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCart } from "@/lib/cart";
import { formatItemCount, formatPrice } from "@/lib/format";
import { FoodIcon } from "./Icons";

const TABS = [
  { href: "/", icon: "home", text: "Genie" },
  { href: "/restaurants", icon: "restaurants", text: "Restaurants" },
  { href: "/orders", icon: "orders", text: "Orders" },
  { href: "/cart", icon: "cart", text: "Cart" },
  { href: "/preferences", icon: "profile", text: "Profile" },
] as const;

/** Whether a link points to the screen that is open. Every path starts with "/", so home needs an exact match. */
export function isOpen(href: string, pathname: string): boolean {
  return href === "/" ? pathname === "/" : pathname.startsWith(href);
}

/** Phone navigation, with a shortcut to the cart while browsing. */
export function PhoneTabs() {
  const pathname = usePathname();
  const { cart, itemCount } = useCart();
  const isBrowsing = pathname.startsWith("/restaurants");

  return (
    <div className="phone-tabs pointer-events-none sticky bottom-0 z-20 px-3 pb-2.5 md:hidden">
      {isBrowsing && itemCount > 0 && (
        <Link
          href="/cart"
          className="pointer-events-auto mb-2.5 flex min-h-13 items-center justify-between rounded-xl bg-good px-4 font-bold text-white"
        >
          <span>
            {formatItemCount(itemCount)} · {formatPrice(cart.subtotal)}
          </span>
          <span>View cart</span>
        </Link>
      )}
      <nav aria-label="Main" className="glass glass-blur pointer-events-auto mx-auto grid max-w-sm grid-cols-5 rounded-full p-1">
        {TABS.map((tab) => (
          <Link
            key={tab.href}
            href={tab.href}
            aria-current={isOpen(tab.href, pathname) ? "page" : undefined}
            className="flex min-h-12 flex-col items-center justify-center rounded-full text-[10.5px] font-semibold text-muted transition-colors aria-[current=page]:bg-white/12 aria-[current=page]:text-ink"
          >
            <span className="relative">
              <FoodIcon name={tab.icon} size={24} />
              {tab.href === "/cart" && itemCount > 0 && (
                <span
                  aria-label={formatItemCount(itemCount)}
                  className="absolute -top-1 -right-2.5 grid h-4 min-w-4 place-items-center rounded-full bg-brand px-1 text-[10px] leading-none font-bold text-white"
                >
                  {itemCount}
                </span>
              )}
            </span>
            {tab.text}
          </Link>
        ))}
      </nav>
    </div>
  );
}
