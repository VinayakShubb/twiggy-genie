"use client";

import { useInView, useReducedMotion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import { DemoChat, LAST_MOMENT } from "./DemoChat";

/** Each step is lit while the example chat is between these moments. */
const STEPS = [
  { title: "Say what you feel like", text: "Type it or say it out loud, the way you would tell a friend.", from: 0 },
  { title: "See what Genie found", text: "One dish that fits your taste, diet and budget, already in your cart. Change anything you like.", from: 2 },
  { title: "Say yes", text: "You see the full total first. Then the order goes to the kitchen and you can follow it.", from: 5 },
];

/** How long to wait before each next moment of the example chat, in milliseconds. */
const PAUSES = [500, 1100, 1500, 1500, 1800, 1300, 1200];

/** The three steps, next to an example chat that plays them. */
export function HowItWorks() {
  const chat = useRef<HTMLDivElement>(null);
  const isVisible = useInView(chat, { amount: 0.45 });
  const wantsLessMotion = useReducedMotion();
  // How far the chat has come. -1 is an empty chat.
  const [played, setPlayed] = useState(-1);
  const moment = wantsLessMotion ? LAST_MOMENT : played;

  // It waits while it is off the screen, and stops at the end so nothing keeps moving next to the text.
  useEffect(() => {
    if (!isVisible || played >= LAST_MOMENT) return;
    const timer = setTimeout(() => setPlayed(played + 1), PAUSES[played + 1]);
    return () => clearTimeout(timer);
  }, [isVisible, played]);

  const currentStep = STEPS.findLastIndex((step) => moment >= step.from);
  return (
    <section id="how-it-works" className="ambient ambient-flip site-width grid items-center gap-10 py-16 lg:grid-cols-[1fr_minmax(0,520px)] lg:gap-20 lg:py-24">
      <div className="flex flex-col gap-8">
        <h2 className="site-title">Dinner in one conversation</h2>
        <ol className="flex flex-col gap-3">
          {STEPS.map(({ title, text }, index) => (
            <li key={title} className="relative rounded-3xl p-5 sm:p-6">
              {/* The glass moves from step to step by fading, so the text never jumps. */}
              <span aria-hidden="true" className={`glass absolute inset-0 rounded-3xl transition-opacity duration-500 ${index === currentStep ? "" : "opacity-0"}`} />
              <div className="relative grid grid-cols-[1.75rem_1fr] gap-x-4">
                <span aria-hidden="true" className={`font-display text-3xl font-bold transition-colors duration-500 ${index === currentStep ? "text-warm" : "text-muted"}`}>
                  {index + 1}
                </span>
                <div>
                  <h3 className="text-xl font-semibold">{title}</h3>
                  <p className="mt-1 max-w-md text-muted">{text}</p>
                </div>
              </div>
            </li>
          ))}
        </ol>
      </div>
      <div ref={chat} className="flex flex-col items-center gap-4">
        <DemoChat moment={moment} />
        <button
          onClick={() => setPlayed(-1)}
          disabled={moment < LAST_MOMENT || wantsLessMotion === true}
          className="min-h-11 px-4 font-semibold text-warm transition-opacity hover:underline disabled:opacity-0"
        >
          Play it again
        </button>
      </div>
    </section>
  );
}
