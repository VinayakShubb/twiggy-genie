"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { createContext, useContext, useState } from "react";
import type { Feeling } from "@/lib/genieFace";
import { MOODS } from "@/lib/moods";
import { LiveGenie } from "./LiveGenie";
import { PlatePicture } from "./PlatePicture";

const TABS = [
  { href: "/login", text: "Log in" },
  { href: "/signup", text: "Sign up" },
];

const FeelingContext = createContext<(feeling: Feeling) => void>(() => {});

/** Lets the form tell Genie how to look. */
export const useGenieFeeling = () => useContext(FeelingContext);

/**
 * What the log in and sign up pages share: the tabs and the glass panel with Genie.
 * It stays in place while the visitor switches between the two, so only the form changes.
 */
export function AccountFrame({ children }: { children: React.ReactNode }) {
  const isSignUp = usePathname() === "/signup";
  const [feeling, setFeeling] = useState<Feeling>("happy");

  return (
    <div className="ambient site-width grid flex-1 items-center gap-6 py-6 lg:grid-cols-2 lg:gap-12 lg:py-14">
      <div className="glass relative hidden min-h-[42rem] flex-col items-center justify-center overflow-hidden rounded-[2.25rem] lg:flex">
        <PlatePicture name="mysore-masala-dosa" isUrgent className="floating absolute -top-10 -left-10 w-60" />
        <PlatePicture name="veg-thali-coastal" isUrgent className="floating absolute -right-16 -bottom-16 w-72 [animation-duration:8s]" />
        <PlatePicture name="kadai-paneer" isUrgent className="floating absolute top-12 right-10 w-32 [animation-duration:6s]" />
        <PlatePicture name="pani-puri" isUrgent className="floating absolute bottom-14 left-12 w-36 [animation-duration:7s]" />
        <LiveGenie mood={MOODS[0]} feeling={feeling} isUrgent className="relative w-72" />
      </div>
      <div className="mx-auto flex w-full max-w-lg flex-col gap-6">
        {/* On phones Genie is smaller and looks over the top of the form. */}
        <LiveGenie mood={MOODS[0]} feeling={feeling} isUrgent className="mx-auto -mb-10 w-36 lg:hidden" />
        <div className="glass glass-blur relative flex flex-col gap-6 rounded-[2.25rem] p-5 sm:p-8">
          <nav aria-label="Account" className="relative grid grid-cols-2 rounded-xl bg-black/35 p-1">
            <span
              aria-hidden="true"
              className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] rounded-lg bg-white/16 transition-transform duration-300 ease-out ${isSignUp ? "translate-x-full" : ""}`}
            />
            {TABS.map(({ href, text }) => (
              <Link
                key={href}
                href={href}
                scroll={false}
                aria-current={isSignUp === (href === "/signup") ? "page" : undefined}
                className="relative grid min-h-11 place-items-center rounded-lg font-semibold text-muted transition-colors hover:text-ink aria-[current=page]:text-ink"
              >
                {text}
              </Link>
            ))}
          </nav>
          <FeelingContext value={setFeeling}>{children}</FeelingContext>
        </div>
      </div>
    </div>
  );
}
