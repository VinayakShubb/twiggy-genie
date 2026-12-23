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
    { href: "/", icon: "home", text: "Genie" },
    { href: "/restaurants", icon: "restaurants", text: "Restaurants" },
    { href: "/orders", icon: "orders", text: "Orders" },
    { href: "/cart", icon: "cart", text: itemCount ? `Cart · ${formatItemCount(itemCount)}` : "Cart" },
    { href: "/preferences", icon: "person", text: "Preferences" },
  ] as const;

  return (
    <header className="sticky top-0 z-20 bg-page/30 backdrop-blur-xl">
      <div className="page flex h-15 items-center gap-3 md:h-18 md:gap-5">
        <Link href="/" className="shrink-0">
          <Brand hideNameOnPhone />
        </Link>
        {profile && (
          <Link href="/preferences" className="flex min-h-11 min-w-0 items-center gap-1.5 font-medium md:max-lg:hidden">
            <span className="text-accent">
              <Icon name="pin" size={20} />
            </span>
            <span className="truncate">{profile.address_text}</span>
          </Link>
        )}
        <nav aria-label="Main" className="ml-auto hidden gap-5 md:flex lg:gap-7">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={isOpen(link.href, pathname) ? "page" : undefined}
              className="flex min-h-11 items-center gap-2 font-semibold whitespace-nowrap hover:text-accent aria-[current=page]:text-accent"
            >
              <Icon name={link.icon} />
              {link.text}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
