"use client";

import { useEffect, useRef, useState } from "react";
import type { Feeling } from "@/lib/genieFace";
import { getSteps, isCopy, MOOD_LOOP, MOODS } from "@/lib/moods";
import { FoodPicture } from "./FoodPicture";
import { Genie } from "./Genie";
import { Icon } from "./Icons";

const SURPRISE_MILLISECONDS = 900;
/** No movement for this long means the slides have stopped. */
const STOPPED_MILLISECONDS = 120;

type Props = {
  /** The part that scrolls. The page owns it, because the mood buttons further down move it too. */
  slides: React.RefObject<HTMLDivElement | null>;
  moodIndex: number;
  onMoodChange: (index: number) => void;
  onShow: (index: number) => void;
};

/**
 * Genie in the middle, with one slide behind it for each mood. The slides use the browser's own sideways scrolling,
 * so a finger, a trackpad, the arrow keys and the buttons all work the same way.
 */
export function MoodStage({ slides, moodIndex, onMoodChange, onShow }: Props) {
  const [pokes, setPokes] = useState(0);
  const [isSurprised, setIsSurprised] = useState(false);
  const mood = MOODS[moodIndex];

  // Open on the right slide. Only the first one matters, because after that the slides decide the mood.
  const firstMood = useRef(moodIndex);
  useEffect(() => {
    slides.current!.scrollTo({ left: (MOODS.length + firstMood.current) * slides.current!.clientWidth, behavior: "instant" });
  }, [slides]);

  useEffect(() => {
    if (pokes === 0) return;
    const timer = setTimeout(() => setIsSurprised(false), SURPRISE_MILLISECONDS);
    return () => clearTimeout(timer);
  }, [pokes]);

  const stopTimer = useRef<ReturnType<typeof setTimeout>>(undefined);
  useEffect(() => () => clearTimeout(stopTimer.current), []);

  /** Go to the same mood in the middle set, so there is always more to swipe on both sides. */
  function returnToMiddle() {
    const { scrollLeft, clientWidth } = slides.current!;
    const place = Math.round(scrollLeft / clientWidth);
    // A finger may be holding the slides between two moods. Then the next stop does it.
    const isBetween = Math.abs(scrollLeft - place * clientWidth) > 2;
    if (isBetween || !isCopy(place)) return;
    slides.current!.scrollTo({ left: (MOODS.length + (place % MOODS.length)) * clientWidth, behavior: "instant" });
  }

  function poke() {
    setPokes(pokes + 1);
    setIsSurprised(true);
  }

  const feeling: Feeling = isSurprised ? "surprised" : mood.feeling;
  return (
    <section aria-label="Moods" className="relative">
      <div
        ref={slides}
        tabIndex={0}
        aria-label="Swipe to change the mood"
        onScroll={(event) => {
          const { scrollLeft, clientWidth } = event.currentTarget;
          const index = Math.round(scrollLeft / clientWidth) % MOODS.length;
          if (index !== moodIndex) onMoodChange(index);
          clearTimeout(stopTimer.current);
          stopTimer.current = setTimeout(returnToMiddle, STOPPED_MILLISECONDS);
        }}
        onClick={poke}
        className="-mt-6 flex snap-x snap-mandatory pt-6 overflow-x-auto overscroll-x-contain outline-none [scrollbar-width:none]"
      >
        {MOOD_LOOP.map(({ title, tint }, place) => (
          <div key={place} aria-hidden={isCopy(place)} className="h-[min(37dvh,440px)] w-full shrink-0 snap-center px-5 text-center sm:h-[clamp(260px,100dvh_-_410px,580px)]">
            <h1
              style={{ color: tint, textShadow: "0 0 28px rgb(21 21 23 / 0.9)" }}
              className="mx-auto max-w-4xl font-display text-[27px] leading-[1.15] font-bold tracking-tight text-balance sm:text-5xl"
            >
              {title}
            </h1>
          </div>
        ))}
      </div>
      <div className="pointer-events-none absolute bottom-0 left-1/2 h-[72%] sm:h-[76%] -translate-x-1/2 [view-transition-name:genie]">
        <Genie mood={mood} feeling={feeling} pokes={pokes} className="h-full" />
      </div>
      <ArrowButton label="Previous mood" side="left" index={(moodIndex + MOODS.length - 1) % MOODS.length} onPress={onShow} />
      <ArrowButton label="Next mood" side="right" index={(moodIndex + 1) % MOODS.length} onPress={onShow} />
    </section>
  );
}

type ArrowProps = { label: string; side: "left" | "right"; index: number; onPress: (index: number) => void };

/** Moves one slide. Phones swipe instead, so it only shows on wider screens. */
function ArrowButton({ label, side, index, onPress }: ArrowProps) {
  return (
    <button
      aria-label={label}
      onClick={() => onPress(index)}
      className={`group glass-clear absolute top-1/2 hidden size-16 place-items-center rounded-full transition duration-300 active:scale-90 md:grid ${
        side === "left" ? "left-6 lg:left-10" : "right-6 rotate-180 lg:right-10"
      }`}
    >
      <span className="transition-transform duration-300 group-hover:-translate-x-1">
        <Icon name="arrow" size={26} strokeWidth={1.4} />
      </span>
    </button>
  );
}

/**
 * One card for each mood, for people who would rather tap than swipe. On phones and tablets the row moves together
 * with the slides, so the card of the mood on screen is always in the middle. On a laptop all the cards fit. The chosen card rises.
 */
export function MoodButtons({ slides, moodIndex, onShow }: Pick<Props, "slides" | "moodIndex" | "onShow">) {
  const row = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const stage = slides.current!;
    function follow() {
      const cards = [...row.current!.children] as HTMLElement[];
      // 1.5 means halfway between the second and the third slide.
      const position = stage.scrollLeft / stage.clientWidth;
      // Browsers round offsetLeft, so measuring across the whole row is more exact than between two cards.
      const cardStep = (cards[cards.length - 1].offsetLeft - cards[0].offsetLeft) / (cards.length - 1);
      row.current!.scrollLeft = position * cardStep;
      // The card in the middle is fully raised (1). One card further away it lies flat (0).
      cards.forEach((card, place) => {
        card.style.setProperty("--raised", String(Math.max(0, 1 - Math.abs(getSteps(position, place)))));
      });
    }
    follow();
    stage.addEventListener("scroll", follow, { passive: true });
    return () => stage.removeEventListener("scroll", follow);
  }, [slides]);

  return (
    <div
      ref={row}
      role="group"
      aria-label="Choose a mood"
      className="flex gap-2.5 overflow-x-auto -my-5 px-[calc(50%-4.5rem)] py-6 [scrollbar-width:none] [view-transition-name:moods] sm:px-[calc(50%-4.75rem)] lg:justify-center lg:px-10"
    >
      {MOOD_LOOP.map(({ name, picture }, place) => (
        <button
          key={place}
          aria-hidden={isCopy(place)}
          tabIndex={isCopy(place) ? -1 : undefined}
          aria-pressed={place % MOODS.length === moodIndex}
          onClick={() => onShow(place % MOODS.length)}
          className={`${isCopy(place) ? "lg:hidden" : ""} group glass relative flex h-20 w-36 shrink-0 items-start overflow-hidden rounded-2xl p-3 text-left text-[15px] leading-tight font-semibold raised-card transition-colors duration-300 hover:border-white/50 aria-pressed:border-white/80 sm:h-24 sm:w-38`}
        >
          {name}
          <FoodPicture
            src={picture}
            className="absolute -right-3 -bottom-4 size-15 rounded-full transition-transform duration-300 group-hover:scale-110 group-aria-pressed:scale-115 sm:size-20"
          />
        </button>
      ))}
    </div>
  );
}
