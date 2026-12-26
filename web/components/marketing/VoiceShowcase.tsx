"use client";

import { AnimatePresence } from "motion/react";
import * as m from "motion/react-m";
import { useState } from "react";
import { MOODS } from "@/lib/moods";
import { LiveGenie } from "./LiveGenie";
import { Reveal } from "./Reveal";

const PHRASES = [
  { language: "Hinglish", code: "hi-Latn", text: "Kuch light chahiye, jaldi." },
  { language: "Hindi", code: "hi", text: "मुझे कुछ हल्का खाना है।" },
  { language: "English", code: "en", text: "Something light for lunch, please." },
];

/** How tall each bar of the sound wave is, compared with the tallest. */
const BARS = [0.3, 0.55, 0.8, 0.45, 1, 0.65, 0.9, 0.5, 0.75, 0.35, 0.6, 0.95, 0.5, 0.8, 0.4, 0.65, 0.3];

/** Shows that people can talk instead of typing. */
export function VoiceShowcase() {
  const [index, setIndex] = useState(0);
  const phrase = PHRASES[index];
  return (
    <section className="ambient ambient-flip site-width py-16 lg:py-24">
      <Reveal>
        <div className="glass grid items-center gap-8 overflow-hidden rounded-[2.25rem] px-6 pt-10 pb-8 sm:px-12 lg:grid-cols-[1.4fr_1fr] lg:py-14">
          <div className="flex flex-col items-start gap-6">
            <h2 className="site-title">Hands full? Talk to Genie.</h2>
            <p className="max-w-lg text-lg text-muted">
              Genie listens, answers out loud in your language, and still waits for your yes. You can talk over it at any time.
            </p>
            <div role="group" aria-label="Choose a language" className="flex flex-wrap gap-2">
              {PHRASES.map(({ language }, place) => (
                <button key={language} aria-pressed={place === index} onClick={() => setIndex(place)} className="chip-warm">
                  {language}
                </button>
              ))}
            </div>
            <div aria-live="polite" className="grid min-h-24 content-start sm:min-h-20">
              <AnimatePresence initial={false}>
                <m.p
                  key={phrase.language}
                  lang={phrase.code}
                  initial={{ opacity: 0, x: 24 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -24 }}
                  transition={{ duration: 0.35 }}
                  className="col-start-1 row-start-1 font-display text-2xl leading-snug font-medium text-warm sm:text-3xl"
                >
                  “{phrase.text}”
                </m.p>
              </AnimatePresence>
            </div>
          </div>
          <div className="flex flex-col items-center gap-6">
            <LiveGenie mood={MOODS[3]} feeling="listening" className="w-56 sm:w-72" />
            <div aria-hidden="true" className="flex h-14 items-center gap-1.5">
              {BARS.map((height, place) => (
                <span key={place} style={{ height: `${height * 100}%`, animationDelay: `${place * -0.13}s` }} className="voice-bar w-1.5 rounded-full bg-warm" />
              ))}
            </div>
          </div>
        </div>
      </Reveal>
    </section>
  );
}
