"use client";

import { useRef } from "react";
import type { Feeling } from "@/lib/genieFace";
import type { Mood } from "@/lib/moods";
import { canTalkOver, getLoudness } from "@/lib/sound";
import { moveTowards, useAnimation } from "@/lib/useAnimation";
import type { VoiceAgent, VoicePhase } from "@/lib/voiceAgent";
import { Genie } from "./Genie";
import { Icon } from "./Icons";

type OpenPhase = Exclude<VoicePhase, "off">;

const TITLES: Record<OpenPhase, string> = {
  listening: "I'm listening",
  reading: "Got it",
  thinking: "Thinking",
  speaking: "Tap to interrupt",
  paused: "Tap me when you want to talk",
};
/** What a tap on Genie does, for people who use a screen reader. */
const ACTIONS: Record<OpenPhase, string> = {
  listening: "Finish speaking",
  reading: "Genie is thinking",
  thinking: "Genie is thinking",
  speaking: "Interrupt Genie",
  paused: "Talk to Genie",
};
const RINGS = [1, 2, 3];

type Props = {
  voice: VoiceAgent;
  mood: Mood;
  /** Genie's face while it speaks. */
  feeling: Feeling;
  progress: string | null;
  /** Before the first message there are no cards, so Genie gets the whole screen. */
  isAlone: boolean;
};

/** Genie during a spoken conversation. It takes the place of the message box, and the cards stay above it. */
export function VoicePanel({ voice, mood, feeling, progress, isAlone }: Props) {
  const phase = voice.phase as OpenPhase;
  const isBusy = phase === "reading" || phase === "thinking";
  const faces: Record<OpenPhase, Feeling> = {
    listening: "calm",
    reading: "thinking",
    thinking: "thinking",
    speaking: feeling,
    paused: "sleepy",
  };
  const title = phase === "speaking" && canTalkOver() ? "Talk or tap to interrupt" : TITLES[phase];

  return (
    <div className={`voice-panel relative flex flex-col items-center text-center ${isAlone ? "flex-1 justify-center gap-6" : "gap-2 pt-3"}`}>
      <button
        aria-label={ACTIONS[phase]}
        onClick={voice.press}
        disabled={isBusy}
        className={`relative grid place-items-center rounded-full ${isAlone ? "size-52 md:size-60" : "size-26 md:size-30"}`}
      >
        <Rings color={mood.tint} />
        <Genie mood={mood} feeling={faces[phase]} isTalking={phase === "speaking"} className="relative h-[62%]" />
      </button>
      <div className={isAlone ? "min-h-24" : "min-h-12"}>
        <p role="status" className={isAlone ? "font-display text-xl font-medium md:text-3xl" : "font-semibold"}>
          {phase === "thinking" && progress ? progress : title}
        </p>
        {voice.problem ? (
          <p role="alert" className="mt-1 text-sm">
            {voice.problem}
          </p>
        ) : (
          <p className="mx-auto mt-1 max-w-md text-sm text-balance text-muted">
            {voice.caption ?? (isAlone ? "Tell me what you feel like eating, in English or Hindi." : null)}
          </p>
        )}
      </div>
      <button className={`glass flex items-center gap-2 rounded-full ${isAlone ? "h-12 px-5" : "absolute top-3 right-0 size-11 justify-center"}`} onClick={voice.close} aria-label="End voice chat">
        <Icon name="close" size={18} />
        {isAlone && "End"}
      </button>
    </div>
  );
}

/** Circles that grow with the user's voice, and with Genie's own voice while it speaks. */
function Rings({ color }: { color: string }) {
  const box = useRef<HTMLSpanElement>(null);
  const level = useRef(0);

  useAnimation((time, step) => {
    level.current = moveTowards(level.current, getLoudness(), 14, step);
    [...box.current!.children].forEach((ring, index) => {
      // A slow breath shows that the screen is alive when nobody speaks.
      const breath = Math.sin(time * 1.8 - index * 0.8) * 0.02;
      const size = 0.7 + index * 0.13 + breath + level.current * (0.12 + index * 0.1);
      (ring as HTMLElement).style.transform = `scale(${size})`;
      (ring as HTMLElement).style.opacity = String((0.3 - index * 0.08) * (0.7 + level.current));
    });
  });

  return (
    <span ref={box} aria-hidden className="pointer-events-none absolute inset-0">
      {RINGS.map((ring) => (
        <span key={ring} className="absolute inset-0 rounded-full" style={{ backgroundColor: color }} />
      ))}
    </span>
  );
}
