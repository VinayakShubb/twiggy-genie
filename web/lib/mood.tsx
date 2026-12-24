"use client";

import { createContext, useContext, useMemo, useState } from "react";
import { getFirstMood, MOODS, type Mood } from "./moods";

type MoodChoice = { mood: Mood; moodIndex: number; setMoodIndex: (index: number) => void };

const MoodContext = createContext<MoodChoice | null>(null);

/** Remembers which Genie the user picked, so every screen can glow in its colour. A page reload starts fresh. */
export function MoodProvider({ children }: { children: React.ReactNode }) {
  const [moodIndex, setMoodIndex] = useState(getFirstMood);
  const value = useMemo(() => ({ mood: MOODS[moodIndex], moodIndex, setMoodIndex }), [moodIndex]);
  return <MoodContext value={value}>{children}</MoodContext>;
}

export function useMood(): MoodChoice {
  const value = useContext(MoodContext);
  if (!value) throw new Error("useMood needs a MoodProvider above it.");
  return value;
}
