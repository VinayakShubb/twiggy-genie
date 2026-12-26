"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { createContext, useContext, useState } from "react";
import type { Feeling } from "@/lib/genieFace";
import { MOODS } from "@/lib/moods";
import { LiveGenie } from "./LiveGenie";

const TABS = [
  { href: "/login", text: "Log in" },
  { href: "/signup", text: "Sign up" },
];

const FeelingContext = createContext<(feeling: Feeling) => void>(() => {});

/** Lets the form tell Genie how to look. */
export const useGenieFeeling = () => useContext(FeelingContext);

/**
 * What the log in and sign up pages share: a dosa that fills half of the screen, Genie in front of it, and the tabs.
 * It stays in place while the visitor switches between the two, so only the form changes.
 */
export function AccountFrame({ children }: { children: React.ReactNode }) {
  const isSignUp = usePathname() === "/signup";
  const [feeling, setFeeling] = useState<Feeling>("happy");

  return (
    <div className="grid flex-1 lg:grid-cols-[1.1fr_1fr]">
      <div className="relative h-40 lg:h-auto">
        <Image src="/large/masala-dosa.webp" alt="" width={774} height={765} unoptimized loading="eager" fetchPriority="high" className="absolute inset-0 size-full object-cover" />
        {/* Genie stands on the edge of the photo, half of it in the form. */}
        <LiveGenie mood={MOODS[0]} feeling={feeling} isUrgent className="absolute right-5 -bottom-10 w-32 lg:-right-24 lg:bottom-12 lg:w-72" />
      </div>
      <div className="flex w-full max-w-lg flex-col gap-7 px-5 pt-8 pb-16 sm:mx-auto sm:px-8 lg:mr-auto lg:ml-32 lg:justify-center lg:px-8 lg:py-16">
        <nav aria-label="Account" className="flex gap-7">
          {TABS.map(({ href, text }) => (
            <Link
              key={href}
              href={href}
              scroll={false}
              aria-current={isSignUp === (href === "/signup") ? "page" : undefined}
              className="grid min-h-11 place-items-center border-b-2 border-transparent text-lg font-semibold text-muted transition-colors hover:text-ink aria-[current=page]:border-warm aria-[current=page]:text-ink"
            >
              {text}
            </Link>
          ))}
        </nav>
        <FeelingContext value={setFeeling}>{children}</FeelingContext>
      </div>
    </div>
  );
}
