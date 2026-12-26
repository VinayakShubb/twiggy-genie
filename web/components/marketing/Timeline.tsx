"use client";

import { useScroll, useSpring } from "motion/react";
import * as m from "motion/react-m";
import { useRef } from "react";
import { Reveal } from "./Reveal";

/** What was made first and what came after it. This is the real order. */
const CHAPTERS = [
  { title: "First came the food", text: "120 restaurants in six cities and 3,000 dishes, each with its price, spice level and allergens." },
  { title: "Then the rules", text: "Before Genie said a word, the promises were fixed: no unsafe dish in a cart, and no order without a yes." },
  { title: "Genie learned to chat", text: "In English, Hindi and Hinglish, and with changes like “make it two” or “something else” on the way." },
  { title: "Genie got a face", text: "Six moods, from very hungry to nearly asleep, each with its own look." },
  { title: "Genie found its voice", text: "Now you can talk instead of typing, and even interrupt." },
];

/** How Genie came to be. The line fills up while the visitor scrolls past the chapters. */
export function Timeline() {
  const list = useRef<HTMLOListElement>(null);
  const { scrollYProgress } = useScroll({ target: list, offset: ["start 75%", "end 55%"] });
  const progress = useSpring(scrollYProgress, { stiffness: 90, damping: 24 });

  return (
    <section className="ambient ambient-flip site-width flex flex-col gap-10 py-16 lg:py-24">
      <Reveal>
        <h2 className="site-title">How Genie came to be</h2>
      </Reveal>
      <ol ref={list} className="relative flex flex-col gap-6 pl-10 md:gap-0 md:pl-0">
        <span aria-hidden="true" className="absolute inset-y-0 left-3 w-1 rounded-full bg-white/12 md:left-1/2 md:-translate-x-1/2">
          <m.span style={{ scaleY: progress }} className="block size-full origin-top rounded-full bg-warm" />
        </span>
        {CHAPTERS.map(({ title, text }, index) => (
          // On wide screens the chapters stand on both sides of the line, and each one starts a little before the last has ended.
          <li key={title} className={`relative md:w-[calc(50%-2.5rem)] ${index % 2 ? "md:ml-auto" : ""} ${index ? "md:-mt-14" : ""}`}>
            <span
              aria-hidden="true"
              className={`absolute top-7 -left-[2.125rem] size-4 rounded-full border-4 border-page bg-warm ring-2 ring-warm ${index % 2 ? "md:-left-12" : "md:-right-12 md:left-auto"}`}
            />
            <Reveal>
              <article className="glass rounded-3xl p-6 sm:p-7">
                <h3 className="text-xl font-semibold sm:text-2xl">{title}</h3>
                <p className="mt-2 leading-relaxed text-ink/80">{text}</p>
              </article>
            </Reveal>
          </li>
        ))}
      </ol>
    </section>
  );
}
