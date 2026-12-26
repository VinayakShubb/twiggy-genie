"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCart } from "@/lib/cart";
import { formatItemCount } from "@/lib/format";
import type { Profile } from "@/lib/types";
import { Brand } from "./Brand";
import { Icon } from "./Icons";
import { isOpen } from "./PhoneTabs";

/** The bar at the top. On phones the links move to the tabs at the bottom. */
export function Header({ profile }: { profile: Profile | null }) {
  const pathname = usePathname();
  const { itemCount } = useCart();
  const links = [
    { href: "/genie", text: "Genie" },
    { href: "/restaurants", text: "Restaurants" },
    { href: "/orders", text: "Orders" },
    { href: "/cart", text: itemCount ? `Cart · ${formatItemCount(itemCount)}` : "Cart" },
    { href: "/preferences", text: "Preferences" },
  ] as const;

  return (
    <header className="sticky top-0 z-20 border-b border-white/8 bg-page/35 backdrop-blur-xl">
      <div className="page flex h-15 items-center gap-3 md:h-18 md:gap-5">
        <Link href="/genie" className="shrink-0">
          <Brand />
        </Link>
        {profile && (
          <Link href="/preferences" className="flex min-h-11 min-w-0 items-center gap-1.5 font-medium md:max-lg:hidden">
            <Icon name="pin" size={20} />
            <span className="truncate">{profile.address_text}</span>
          </Link>
        )}
        <nav aria-label="Main" className="-mr-4 ml-auto hidden gap-1 md:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={isOpen(link.href, pathname) ? "page" : undefined}
              className="flex min-h-10 items-center rounded-full px-4 font-medium whitespace-nowrap text-ink/80 transition hover:text-ink aria-[current=page]:bg-white/12 aria-[current=page]:text-ink"
            >
              {link.text}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
