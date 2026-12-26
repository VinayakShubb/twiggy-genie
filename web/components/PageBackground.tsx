"use client";

import { usePathname } from "next/navigation";
import { useMood } from "@/lib/mood";
import { getReadingBackground } from "@/lib/moods";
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
 * The moving background of every screen of the app except Genie, which has its own with more colours. This one glows in
 * the colour of the Genie the user picked.
 * It stays in place while the user goes from page to page, so the movement never starts over.
 */
export function PageBackground() {
  const pathname = usePathname();
  const { mood } = useMood();
  if (pathname === "/genie") return null;
  return <FluidBackground colors={getReadingBackground(mood)} strength={getGlow(pathname)} />;
}
