"use client";

import { useMotionValueEvent, useScroll } from "motion/react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef, useState } from "react";
import { Brand } from "@/components/Brand";
import { Icon } from "@/components/Icons";
import { useSession } from "@/lib/session";
import { NAV_LINKS } from "@/lib/site";
import { GenieButton } from "./GenieButton";

/** After this many pixels the bar gets its glass, so the page can scroll under it. */
const GLASS_AFTER = 12;

/** The bar at the top of every public page. On small screens the links move into a drawer. */
export function SiteNav() {
  const pathname = usePathname();
  const { session } = useSession();
  const drawer = useRef<HTMLDialogElement>(null);
  const [isScrolled, setIsScrolled] = useState(false);
  const { scrollY } = useScroll();
  // Setting the same value again does nothing, so this only redraws when the line is crossed.
  useMotionValueEvent(scrollY, "change", (pixels) => setIsScrolled(pixels > GLASS_AFTER));

  const isLoggedIn = session.status === "logged-in";
  // Both buttons open the log in page, so they would do nothing there.
  const isAccountPage = pathname === "/login" || pathname === "/signup";
  const closeDrawer = () => drawer.current!.close();

  return (
    <header className="sticky top-0 z-30">
      <div
        aria-hidden="true"
        className={`absolute inset-0 border-b border-white/10 bg-page/70 backdrop-blur-xl transition-opacity duration-300 ${isScrolled ? "" : "opacity-0"}`}
      />
      <div className="site-width relative flex h-16 items-center gap-6 lg:h-18">
        <Link href="/" className="shrink-0">
          <Brand />
        </Link>
        <nav aria-label="Main" className="hidden gap-1 lg:flex">
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={link.href === pathname ? "page" : undefined}
              className="nav-link flex min-h-10 items-center px-3.5 font-medium text-ink/80 transition-colors hover:text-ink aria-[current=page]:text-ink"
            >
              {link.text}
            </Link>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-2 sm:gap-3">
          {!isLoggedIn && !isAccountPage && (
            <Link href="/login" className="hidden min-h-11 items-center px-3 font-semibold hover:text-warm sm:flex">
              Log in
            </Link>
          )}
          {!isAccountPage && <GenieButton className="min-h-11! px-4!" />}
          <button
            aria-label="Open the menu"
            onClick={() => drawer.current!.showModal()}
            className="glass grid size-11 place-items-center rounded-xl lg:hidden"
          >
            <Icon name="menu" />
          </button>
        </div>
      </div>
      {/* A real dialog keeps the keyboard inside, closes with Escape and gives the focus back afterwards. */}
      <dialog
        ref={drawer}
        aria-label="Menu"
        // A click next to the panel lands on the dialog itself.
        onClick={(event) => event.target === event.currentTarget && closeDrawer()}
        className="drawer"
      >
        <div className="flex min-h-full flex-col gap-8 p-5">
          <button aria-label="Close the menu" onClick={closeDrawer} className="glass ml-auto grid size-11 place-items-center rounded-xl">
            <Icon name="close" />
          </button>
          <nav aria-label="Menu" className="flex flex-col">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={closeDrawer}
                aria-current={link.href === pathname ? "page" : undefined}
                className="flex min-h-14 items-center font-display text-xl font-semibold aria-[current=page]:text-warm"
              >
                {link.text}
              </Link>
            ))}
            {!isLoggedIn && (
              <Link href="/login" onClick={closeDrawer} className="flex min-h-14 items-center font-display text-xl font-semibold">
                Log in
              </Link>
            )}
          </nav>
        </div>
      </dialog>
    </header>
  );
}
