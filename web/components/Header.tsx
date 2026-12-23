"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCart } from "@/lib/cart";
import { formatItemCount } from "@/lib/format";
import type { Profile } from "@/lib/types";
import { Brand } from "./Brand";
import { Icon } from "./Icons";

/** The bar at the top. On phones the links move to the tabs at the bottom. */
export function Header({ profile }: { profile: Profile | null }) {
  const pathname = usePathname();
  const { itemCount } = useCart();
  const links = [
    { href: "/genie", icon: "genie", text: "Ask Genie" },
    { href: "/orders", icon: "orders", text: "Orders" },
    { href: "/cart", icon: "cart", text: itemCount ? `Cart · ${formatItemCount(itemCount)}` : "Cart" },
    { href: "/preferences", icon: "person", text: "Preferences" },
  ] as const;

  return (
    <header className="sticky top-0 z-20 border-b border-line bg-white">
      <div className="page flex h-15 items-center gap-3 md:h-18 md:gap-5">
        <Link href="/">
          <Brand hideNameOnPhone />
        </Link>
        {profile && (
          <Link href="/preferences" className="flex min-h-11 min-w-0 items-center gap-1.5 font-medium">
            <span className="text-brand">
              <Icon name="pin" size={20} />
            </span>
            <span className="truncate">{profile.address_text}</span>
          </Link>
        )}
        <nav aria-label="Main" className="ml-auto hidden gap-6 md:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={pathname.startsWith(link.href) ? "page" : undefined}
              className="flex min-h-11 items-center gap-2 font-semibold whitespace-nowrap hover:text-brand aria-[current=page]:text-brand"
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
