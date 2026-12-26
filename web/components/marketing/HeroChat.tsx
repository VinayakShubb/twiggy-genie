"use client";

import { AnimatePresence, useInView, useReducedMotion } from "motion/react";
import * as m from "motion/react-m";
import { useEffect, useRef, useState } from "react";
import { FOOD_LINES } from "@/lib/foodLines";
import { MOODS, type Mood } from "@/lib/moods";
import { LiveGenie } from "./LiveGenie";
import { TypingDots, UserBubble } from "./Phone";
import { PlatePicture, type PlateName } from "./PlatePicture";

type Exchange = { ask: string; reply: string; mood: Mood; plate: PlateName };

const [, SPICY, , LIGHT, LATE_NIGHT] = MOODS;

/** The questions and answers are the app's own: the ideas and headings of its moods, and the lines it shows while you wait. */
const EXCHANGES: Exchange[] = [
  { ask: "kuch spicy chahiye, under ₹300", reply: FOOD_LINES[9], mood: SPICY, plate: "mysore-masala-dosa" },
  { ask: LIGHT.ideas[0], reply: LIGHT.title, mood: LIGHT, plate: "paneer-tikka-salad" },
  { ask: SPICY.ideas[0], reply: SPICY.title, mood: SPICY, plate: "kadai-paneer" },
  { ask: LATE_NIGHT.ideas[1], reply: LATE_NIGHT.title, mood: LATE_NIGHT, plate: "veg-manchurian" },
];

/** What happens in one exchange, and how long each part takes in milliseconds. */
const LETTER = 42;
const PAUSES = { typed: 350, thinking: 1100, answered: 2800 };
const POP = { type: "spring", stiffness: 420, damping: 24 } as const;

/**
 * Short chats with Genie, one after another. Every chat brings its own plate of food.
 * It is drawn over the phone and not inside it, so that the plate can lie half on the phone and half next to it.
 */
export function HeroChat() {
  const box = useRef<HTMLDivElement>(null);
  const isVisible = useInView(box);
  const wantsLessMotion = useReducedMotion();
  const [index, setIndex] = useState(0);
  const [letters, setLetters] = useState(0);
  const [part, setPart] = useState<"typing" | "thinking" | "answered">("typing");
  const { ask, reply, mood, plate } = EXCHANGES[index];

  useEffect(() => {
    if (!isVisible) return;
    function goOn() {
      if (wantsLessMotion) {
        // One finished chat that stays. It can't be the first thing drawn, because the server doesn't know this setting.
        setLetters(ask.length);
        setPart("answered");
        return;
      }
      if (part === "typing" && letters < ask.length) setLetters(letters + 1);
      else if (part === "typing") setPart("thinking");
      else if (part === "thinking") setPart("answered");
      else {
        setIndex((index + 1) % EXCHANGES.length);
        setLetters(0);
        setPart("typing");
      }
    }
    const pause = part === "typing" ? (letters < ask.length ? LETTER : PAUSES.typed) : PAUSES[part];
    const timer = setTimeout(goOn, wantsLessMotion ? 0 : pause);
    return () => clearTimeout(timer);
  }, [isVisible, wantsLessMotion, index, letters, part, ask]);

  return (
    <div ref={box} aria-hidden="true" className="absolute inset-0">
      <AnimatePresence initial={false}>
        <m.div
          key={plate}
          initial={{ opacity: 0, x: 220, rotate: 80 }}
          animate={{ opacity: 1, x: 0, rotate: 0 }}
          exit={{ opacity: 0, x: 180, rotate: 60 }}
          transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
          className="hero-plate"
        >
          <PlatePicture name={plate} isUrgent className="size-full" />
        </m.div>
      </AnimatePresence>
      <AnimatePresence initial={false}>
        <m.div key={index} exit={{ opacity: 0 }} transition={{ duration: 0.3 }} className="hero-bubbles">
          <m.div initial={{ scale: 0.7, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={POP} className="origin-bottom-right">
            <UserBubble className="shadow-[0_14px_30px_rgb(0_0_0/0.45)]">
              {/* The bubble has its full size from the start, so nothing around it moves while the letters appear. */}
              {ask.slice(0, letters)}
              <span className="opacity-0">{ask.slice(letters)}</span>
            </UserBubble>
          </m.div>
          <div className="hero-reply">
            {part === "thinking" && <TypingDots />}
            {part === "answered" && (
              <m.p initial={{ scale: 0.8, opacity: 0, y: 10 }} animate={{ scale: 1, opacity: 1, y: 0 }} transition={POP} className="origin-top-left leading-relaxed">
                {reply}
              </m.p>
            )}
          </div>
        </m.div>
      </AnimatePresence>
      <LiveGenie mood={mood} feeling={part === "thinking" ? "thinking" : mood.feeling} isUrgent className="hero-genie" />
    </div>
  );
}
