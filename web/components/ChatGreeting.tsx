"use client";

import { useState } from "react";
import { FOOD_LINES } from "@/lib/foodLines";
import type { Feeling } from "@/lib/genieFace";
import { getGreeting } from "@/lib/greeting";
import type { Mood } from "@/lib/moods";
import { Genie } from "./Genie";

/** The middle of an empty chat: Genie, a hello and a line about the weather or food. It leaves when the first message is sent. */
export function ChatGreeting({ mood, feeling, weatherLine }: { mood: Mood; feeling: Feeling; weatherLine: string | null }) {
  // Picked once, so the line doesn't change while someone reads it.
  const [line] = useState(() => FOOD_LINES[Math.floor(Math.random() * FOOD_LINES.length)]);
  return (
    <div className="flex flex-1 flex-col items-center justify-center pb-4 text-center">
      <div className="h-24 [view-transition-name:genie] md:h-32">
        <Genie mood={mood} feeling={feeling} className="h-full" />
      </div>
      <h1 className="mt-5 font-display text-xl font-medium tracking-tight md:text-3xl">{getGreeting()}</h1>
      <p className="mt-2.5 max-w-[17rem] text-sm text-balance [@media(max-height:520px)]:hidden text-muted md:max-w-sm md:text-base">{weatherLine ?? line}</p>
    </div>
  );
}
