"use client";

import { useState } from "react";
import { FoodPicture } from "@/components/FoodPicture";
import { MOODS } from "@/lib/moods";
import { LiveGenie } from "./LiveGenie";
import { Reveal } from "./Reveal";

/** Example requests for each mood. Genie changes its look with the mood, as in the app. */
export function PeopleAsk() {
  const [moodIndex, setMoodIndex] = useState(0);
  const mood = MOODS[moodIndex];
  return (
    <section className="ambient ambient-flip site-width flex flex-col gap-8 py-16 lg:py-24">
      <Reveal>
        <h2 className="site-title max-w-3xl">How people use Genie</h2>
        <p className="mt-4 max-w-xl text-lg text-muted">Pick a mood and see what you could say.</p>
      </Reveal>
      <Reveal className="grid items-center gap-6 lg:grid-cols-[1fr_1.1fr_1fr]">
        <div role="group" aria-label="Choose a mood" className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-2">
          {MOODS.map(({ name, picture }, index) => (
            <button key={name} aria-pressed={index === moodIndex} onClick={() => setMoodIndex(index)} className="chip-warm h-15! justify-start! gap-3 rounded-2xl! px-2.5!">
              <FoodPicture src={picture} className="size-10 rounded-full" />
              {name}
            </button>
          ))}
        </div>
        <LiveGenie mood={mood} feeling={mood.feeling} className="mx-auto w-full max-w-[22rem] lg:max-w-none" />
        <ul aria-live="polite" className="flex flex-col gap-3">
          {mood.ideas.map((idea, index) => (
            // The mood in the key replays the entrance when the ideas change.
            <li
              key={`${mood.name} ${idea}`}
              style={{ animationDelay: `${index * 0.09}s` }}
              className="glass animate-[rise_.45s_both] rounded-3xl rounded-bl-md px-6 py-5 text-xl font-medium lg:text-2xl"
            >
              “{idea}”
            </li>
          ))}
        </ul>
      </Reveal>
    </section>
  );
}
