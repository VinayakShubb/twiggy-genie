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
 * The small Genie above the message box. While it works it rides along a loading bar, going through its moods,
 * with a line about food to read. Nobody knows how long an answer takes, so the bar slows down and never reaches the end.
 */
export function GenieStatus({ mood, feeling, pokes, progress, children }: Props) {
  const isWorking = progress !== null;
  const changes = useCounter(isWorking);
  // The first face is "thinking". A quick answer shows nothing else.
  const workingMood = changes === 0 ? mood : MOODS[changes % MOODS.length];
  const workingFeeling = changes === 0 ? "thinking" : workingMood.feeling;

  const speed = isWorking ? "duration-[14s] ease-[cubic-bezier(0.1,0.75,0.25,1)]" : "duration-500 ease-out";
  return (
    <div className={isWorking ? "glass glass-blur rounded-2xl p-3 pt-2" : "px-1"}>
      <div className={`relative flex h-14 items-end sm:h-22 ${isWorking ? "overflow-x-clip" : ""}`}>
        <div className={`pointer-events-none absolute inset-0 transition-transform ${speed} ${isWorking ? "translate-x-[82%]" : ""}`}>
          <div className="absolute bottom-0 left-0 h-full [view-transition-name:genie]">
            <Genie
              mood={isWorking ? workingMood : mood}
              feeling={isWorking ? workingFeeling : feeling}
              pokes={pokes + changes}
              className="h-full"
            />
          </div>
        </div>
        {!isWorking && (
          <div className="-mr-5 ml-17 flex min-w-0 flex-1 animate-[rise_.35s_both] gap-2 overflow-x-auto p-1 pr-5 pb-2 sm:mr-0 sm:pr-1 sm:pb-3 [scrollbar-width:none] sm:ml-27">
            {children}
          </div>
        )}
      </div>
      {isWorking && (
        <>
          <div className="h-1.5 overflow-hidden rounded-full bg-white/14">
            <div
              style={{ backgroundColor: workingMood.tint }}
              className="h-full origin-left animate-[load_14s_cubic-bezier(0.1,0.75,0.25,1)_both] rounded-full"
            />
          </div>
          <p role="status" className="pt-2.5 font-semibold">
            {progress}…
          </p>
          <p key={Math.floor(changes / CHANGES_PER_LINE)} className="min-h-12 animate-[rise_.4s_both] text-sm text-muted sm:min-h-6 sm:text-[15px]">
            {getFoodLine(pokes + Math.floor(changes / CHANGES_PER_LINE))}
          </p>
        </>
      )}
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
