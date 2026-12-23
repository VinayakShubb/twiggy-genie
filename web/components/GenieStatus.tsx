"use client";

import { useEffect, useState } from "react";
import { FOOD_LINES } from "@/lib/foodLines";
import type { Feeling } from "@/lib/genieFace";
import { MOODS, type Mood } from "@/lib/moods";
import { Genie } from "./Genie";

const CHANGE_MILLISECONDS = 1500;
/** Each food line stays for this many changes of mood, so there is time to read it. */
const CHANGES_PER_LINE = 3;

type Props = {
  mood: Mood;
  feeling: Feeling;
  pokes: number;
  /** What Genie is doing right now, or null when it is waiting for the user. */
  progress: string | null;
  /** Shown next to Genie while it waits. */
  children: React.ReactNode;
};

/**
 * The small Genie above the message box. While it works it stands in the middle and goes through its moods, with a
 * line about food to read. Nobody knows how long an answer takes, so the bar slows down and never reaches the end.
 */
export function GenieStatus({ mood, feeling, pokes, progress, children }: Props) {
  const isWorking = progress !== null;
  const changes = useCounter(isWorking);
  // The first face is "thinking". A quick answer shows nothing else.
  const workingMood = changes === 0 ? mood : MOODS[changes % MOODS.length];
  const workingFeeling = changes === 0 ? "thinking" : workingMood.feeling;

  if (isWorking) {
    const lineIndex = Math.floor(changes / CHANGES_PER_LINE);
    return (
      <div className="flex flex-col items-center pb-3 text-center">
        <div className="pointer-events-none h-14 [view-transition-name:genie] sm:h-18">
          <Genie mood={workingMood} feeling={workingFeeling} pokes={pokes + changes} className="h-full" />
        </div>
        <div className="mt-2 h-1 w-24 overflow-hidden rounded-full bg-white/14">
          <div
            style={{ backgroundColor: workingMood.tint }}
            className="h-full origin-left animate-[load_14s_cubic-bezier(0.1,0.75,0.25,1)_both] rounded-full"
          />
        </div>
        <p role="status" className="mt-2 text-sm font-medium">
          {progress}…
        </p>
        {/* Room for two lines, so nothing jumps when a longer one comes. */}
        <p key={lineIndex} className="mt-0.5 min-h-10 max-w-xs animate-[rise_.4s_both] text-sm text-balance text-muted">
          {getFoodLine(pokes + lineIndex)}
        </p>
      </div>
    );
  }

  return (
    <div className="flex h-14 items-end px-1 sm:h-22">
      <div className="pointer-events-none h-full shrink-0 [view-transition-name:genie]">
        <Genie mood={mood} feeling={feeling} pokes={pokes} className="h-full" />
      </div>
      <div className="-mr-5 flex min-w-0 flex-1 animate-[rise_.35s_both] gap-2 overflow-x-auto p-1 pr-5 pb-2 [scrollbar-width:none] sm:mr-0 sm:pr-1 sm:pb-3">
        {children}
      </div>
    </div>
  );
}

function getFoodLine(index: number): string {
  return FOOD_LINES[index % FOOD_LINES.length];
}

/** Counts up while something is running, and starts at 0 again the next time. */
function useCounter(isRunning: boolean): number {
  const [count, setCount] = useState(0);
  useEffect(() => {
    if (!isRunning) return;
    const timer = setInterval(() => setCount((before) => before + 1), CHANGE_MILLISECONDS);
    return () => {
      clearInterval(timer);
      setCount(0);
    };
  }, [isRunning]);
  return count;
}
