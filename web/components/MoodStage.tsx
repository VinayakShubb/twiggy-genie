"use client";

import { useEffect, useRef, useState } from "react";
import { useChat } from "@/lib/chat";
import type { Feeling } from "@/lib/genieFace";
import { MOODS } from "@/lib/moods";
import { FoodPicture } from "./FoodPicture";
import { Genie } from "./Genie";
import { GenieBar } from "./GenieBar";
import { Icon } from "./Icons";

const SURPRISE_MILLISECONDS = 900;

type Props = { moodIndex: number; onMoodChange: (index: number) => void };

/**
 * Genie in the middle, with one slide behind it for each mood. The slides use the browser's own sideways scrolling,
 * so a finger, a trackpad, the arrow keys and the buttons all work the same way.
 */
export function MoodStage({ moodIndex, onMoodChange }: Props) {
  const { send } = useChat();
  const slides = useRef<HTMLDivElement>(null);
  const [isTyping, setIsTyping] = useState(false);
  const [pokes, setPokes] = useState(0);
  const [isSurprised, setIsSurprised] = useState(false);
  const mood = MOODS[moodIndex];

  // Open on the right slide. Only the first one matters, because after that the slides decide the mood.
  const firstMood = useRef(moodIndex);
  useEffect(() => {
    slides.current!.scrollLeft = firstMood.current * slides.current!.clientWidth;
  }, []);

  useEffect(() => {
    if (pokes === 0) return;
    const timer = setTimeout(() => setIsSurprised(false), SURPRISE_MILLISECONDS);
    return () => clearTimeout(timer);
  }, [pokes]);

  function showSlide(index: number) {
    slides.current!.scrollTo({ left: index * slides.current!.clientWidth, behavior: "smooth" });
  }

  function poke() {
    setPokes(pokes + 1);
    setIsSurprised(true);
  }

  let feeling: Feeling = mood.feeling;
  if (isTyping) feeling = "listening";
  if (isSurprised) feeling = "surprised";

  return (
    <div className="flex flex-1 flex-col justify-between gap-4 pt-3 md:justify-center md:gap-6">
      <section aria-label="Moods" className="relative">
        <div
          ref={slides}
          tabIndex={0}
          aria-label="Swipe to change the mood"
          onScroll={(event) => {
            const { scrollLeft, clientWidth } = event.currentTarget;
            const index = Math.round(scrollLeft / clientWidth);
            if (index !== moodIndex) onMoodChange(index);
          }}
          onClick={poke}
          className="flex snap-x snap-mandatory overflow-x-auto overscroll-x-contain outline-none [scrollbar-width:none]"
        >
          {MOODS.map(({ name, title }) => (
            <div key={name} className="h-[min(43dvh,440px)] sm:h-[min(52dvh,520px)] w-full shrink-0 snap-center px-4 text-center">
              <h1 className="text-[34px] leading-[1.1] font-bold tracking-tight text-balance sm:text-6xl">{title}</h1>
            </div>
          ))}
        </div>
        <Genie
          mood={mood}
          feeling={feeling}
          pokes={pokes}
          className="pointer-events-none absolute bottom-0 left-1/2 h-[84%] -translate-x-1/2"
        />
        <ArrowButton label="Previous mood" side="left" index={moodIndex - 1} onPress={showSlide} />
        <ArrowButton label="Next mood" side="right" index={moodIndex + 1} onPress={showSlide} />
      </section>

      <div className="page flex max-w-3xl flex-col gap-3">
        {/* The key replays the entrance when the ideas change. */}
        <div key={mood.name} className="flex animate-[rise_.45s_both] flex-wrap justify-center gap-2">
          {mood.ideas.map((idea) => (
            <button key={idea} className="chip" onClick={() => send(idea)}>
              {idea}
            </button>
          ))}
        </div>
        <GenieBar placeholder="Tell Genie what you want" onTyping={setIsTyping} />
      </div>

      <div role="group" aria-label="Choose a mood" className="page flex gap-2.5 overflow-x-auto py-1 [scrollbar-width:none] lg:justify-center">
        {MOODS.map(({ name, picture }, index) => (
          <button
            key={name}
            aria-pressed={index === moodIndex}
            onClick={() => showSlide(index)}
            className="glass relative flex h-20 items-start w-27 shrink-0 overflow-hidden rounded-2xl p-3 text-left text-[15px] leading-tight font-semibold transition hover:border-white/40 aria-pressed:border-white/70 aria-pressed:bg-white/15 sm:h-24 sm:w-36"
          >
            {name}
            <FoodPicture
              src={`/food/${picture}.svg`}
              className="absolute -right-4 -bottom-5 size-16 rounded-full sm:size-20"
            />
          </button>
        ))}
      </div>
    </div>
  );
}

type ArrowProps = { label: string; side: "left" | "right"; index: number; onPress: (index: number) => void };

/** Moves one slide. Phones swipe instead, so it only shows on wider screens. */
function ArrowButton({ label, side, index, onPress }: ArrowProps) {
  return (
    <button
      aria-label={label}
      disabled={index < 0 || index >= MOODS.length}
      onClick={() => onPress(index)}
      className={`glass absolute top-1/2 hidden size-13 place-items-center rounded-full transition hover:border-white/50 disabled:opacity-0 md:grid ${
        side === "left" ? "left-[8%]" : "right-[8%] -scale-x-100"
      }`}
    >
      <Icon name="back" />
    </button>
  );
}
