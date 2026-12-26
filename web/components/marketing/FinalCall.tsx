"use client";

import { useCallback, useRef } from "react";
import { MOODS } from "@/lib/moods";
import { BIG_SCREEN, SMALL_SCREEN, useScrollStory, type BuildStory } from "@/lib/scroll";
import { GenieButton } from "./GenieButton";
import { LiveGenie } from "./LiveGenie";
import { Magnetic } from "./Magnetic";

/** The last screen before the footer: one word ("say it"), and Genie climbing up in front of it to listen. */
export function FinalCall() {
  const section = useRef<HTMLElement>(null);

  const build = useCallback<BuildStory>((gsap, root) => {
    gsap
      .timeline({ defaults: { ease: "none" }, scrollTrigger: { trigger: root, start: "top 80%", end: "bottom bottom", scrub: true } })
      .from(".final-word", { yPercent: 45, scale: 0.8 }, 0)
      .from(".final-genie", { yPercent: 70 }, 0);
  }, []);
  useScrollStory(section, BIG_SCREEN, build);
  useScrollStory(section, SMALL_SCREEN, build);

  return (
    <section ref={section} className="final">
      <h2 lang="hi-Latn" className="final-word">
        Bolo.
      </h2>
      <LiveGenie mood={MOODS[0]} feeling="listening" className="final-genie" />
      <Magnetic>
        <GenieButton className="min-h-16! px-10! text-xl" />
      </Magnetic>
    </section>
  );
}
