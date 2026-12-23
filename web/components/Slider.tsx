"use client";

import { useEffect, useRef, useState } from "react";
import { Icon } from "./Icons";

/** How much of the visible width one press of an arrow moves. A little less than all of it keeps the last card in view. */
const PAGE = 0.8;

/** A row of cards that slides sideways, by finger, trackpad or the glass arrows. It has no scroll bar. */
export function Slider({ label, children }: { label: string; children: React.ReactNode }) {
  const track = useRef<HTMLDivElement>(null);
  const cards = useRef<HTMLDivElement>(null);
  const [hasMore, setHasMore] = useState({ left: false, right: false });

  function checkEnds() {
    // The browser can measure once more after the user has left the page.
    if (!track.current) return;
    const { scrollLeft, clientWidth, scrollWidth } = track.current;
    // Browsers round these numbers, so the last pixel doesn't count.
    const left = scrollLeft > 1;
    const right = scrollLeft + clientWidth < scrollWidth - 1;
    // Keeping the old object when nothing changed avoids a redraw for every pixel of scrolling.
    setHasMore((before) => (before.left === left && before.right === right ? before : { left, right }));
  }

  // The arrows depend on the space there is, which changes with the window and with the cards.
  useEffect(() => {
    const observer = new ResizeObserver(checkEnds);
    observer.observe(track.current!);
    observer.observe(cards.current!);
    return () => observer.disconnect();
  }, []);

  function slide(direction: 1 | -1) {
    track.current!.scrollBy({ left: direction * PAGE * track.current!.clientWidth, behavior: "smooth" });
  }

  // The row fades out on a side that has more cards.
  const fade = `linear-gradient(to right, ${hasMore.left ? "transparent" : "#000"}, #000 90px calc(100% - 90px), ${hasMore.right ? "transparent" : "#000"})`;
  return (
    <div role="group" aria-label={label} className="group/slider relative -mx-4 sm:-mx-6 lg:-mx-10">
      <div
        ref={track}
        onScroll={checkEnds}
        style={{ maskImage: fade }}
        className="relative snap-x scroll-px-4 overflow-x-auto overscroll-x-contain [scrollbar-width:none] sm:scroll-px-6 lg:scroll-px-10"
      >
        <div ref={cards} className="flex w-max gap-3 px-4 py-2 sm:gap-4 sm:px-6 lg:px-10">
          {children}
        </div>
      </div>
      <Arrow label={`${label}: back`} side="left" isShown={hasMore.left} onPress={() => slide(-1)} />
      <Arrow label={`${label}: more`} side="right" isShown={hasMore.right} onPress={() => slide(1)} />
    </div>
  );
}

type ArrowProps = { label: string; side: "left" | "right"; isShown: boolean; onPress: () => void };

/** Only shown when there is more on its side. Phones swipe instead. */
function Arrow({ label, side, isShown, onPress }: ArrowProps) {
  return (
    <div
      className={`pointer-events-none absolute inset-y-0 hidden items-center transition-opacity duration-300 md:flex ${side === "left" ? "left-3" : "right-3"} ${
        isShown ? "" : "opacity-0"
      }`}
    >
      <button
        aria-label={label}
        disabled={!isShown}
        onClick={onPress}
        className={`glass-clear glass-blur grid size-12 place-items-center rounded-full transition hover:scale-110 active:scale-95 ${
          isShown ? "pointer-events-auto" : ""
        } ${side === "right" ? "-scale-x-100 hover:-scale-x-110" : ""}`}
      >
        <Icon name="arrow" strokeWidth={1.6} />
      </button>
    </div>
  );
}
