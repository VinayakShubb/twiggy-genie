"use client";

import { usePathname } from "next/navigation";
import { useState } from "react";
import { getFirstMood, MOODS } from "@/lib/moods";
import { FluidBackground, READING_GLOW } from "./FluidBackground";

const PANEL_GLOW = 0.6;

/**
 * The moving background of every screen except home, which has its own because the colours follow the mood there.
 * It stays in place while the user goes from page to page, so the movement never starts over.
 */
export function PageBackground() {
  const pathname = usePathname();
  const [mood] = useState(() => MOODS[getFirstMood()]);
  if (pathname === "/") return null;
  // Preferences are on glass panels, so the glow can be stronger there without getting in the way of the text.
  return <FluidBackground colors={mood.background} strength={pathname === "/preferences" ? PANEL_GLOW : READING_GLOW} />;
}
