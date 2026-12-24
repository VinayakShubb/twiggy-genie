"use client";

import { usePathname } from "next/navigation";
import { useState } from "react";
import { getFirstMood, MOODS } from "@/lib/moods";
import { FluidBackground, READING_GLOW } from "./FluidBackground";

/** Preferences are on glass panels, so the glow can be stronger there without getting in the way of the text. */
const PANEL_GLOW = 0.6;
/** Restaurants and menus are full of photos, names and prices, so the glow is only a hint there. */
const HINT_GLOW = 0.17;

function getGlow(pathname: string): number {
  if (pathname === "/preferences") return PANEL_GLOW;
  if (pathname.startsWith("/restaurants")) return HINT_GLOW;
  return READING_GLOW;
}

/**
 * The moving background of every screen except home, which has its own because the colours follow the mood there.
 * It stays in place while the user goes from page to page, so the movement never starts over.
 */
export function PageBackground() {
  const pathname = usePathname();
  const [mood] = useState(() => MOODS[getFirstMood()]);
  if (pathname === "/") return null;
  return <FluidBackground colors={mood.background} strength={getGlow(pathname)} />;
}
