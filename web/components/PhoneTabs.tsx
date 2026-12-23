"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCart } from "@/lib/cart";
import { formatItemCount, formatPrice } from "@/lib/format";
import { Icon } from "./Icons";

const TABS = [
  { href: "/", icon: "home", text: "Home" },
  { href: "/genie", icon: "genie", text: "Genie" },
  { href: "/orders", icon: "orders", text: "Orders" },
  { href: "/preferences", icon: "person", text: "Preferences" },
] as const;

/** Phone navigation, with a shortcut to the cart while browsing. */
export function PhoneTabs() {
  const pathname = usePathname();
  const { cart, itemCount } = useCart();
  const isBrowsing = pathname === "/" || pathname.startsWith("/restaurants");

  return (
    <div className="sticky bottom-0 z-20 md:hidden">
      {isBrowsing && itemCount > 0 && (
        <Link
          href="/cart"
          className="mx-3 mb-2.5 flex min-h-13 items-center justify-between rounded-xl bg-good px-4 font-bold text-white"
        >
          <span>
            {formatItemCount(itemCount)} · {formatPrice(cart.subtotal)}
          </span>
          <span>View cart</span>
        </Link>
      )}
      <nav aria-label="Main" className="grid grid-cols-4 border-t border-line bg-white px-1.5 pt-1.5 pb-3">
        {TABS.map((tab) => (
          <Link
            key={tab.href}
            href={tab.href}
            aria-current={(tab.href === "/" ? pathname === "/" : pathname.startsWith(tab.href)) ? "page" : undefined}
            className="flex min-h-12 flex-col items-center gap-0.5 text-[13px] font-semibold aria-[current=page]:text-brand"
          >
            <Icon name={tab.icon} />
            {tab.text}
          </Link>
        ))}
      </nav>
    </div>
  );
}
