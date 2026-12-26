"use client";

import { useEffect } from "react";
import { BIG_SCREEN, loadScrollTools } from "@/lib/scroll";

/** Fingers already scroll smoothly, so this is only for a mouse or trackpad. */
const HAS_MOUSE = "(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)";

/**
 * Softens the steps of a mouse wheel with Lenis, and keeps the scroll animations in time with it.
 * It has to be the last part of a page: the sections above it must have their final height first.
 */
export function SmoothScroll() {
  useEffect(() => {
    let isGone = false;
    let undo = () => {};
    async function start() {
      const hasMouse = window.matchMedia(HAS_MOUSE).matches;
      // On a phone there is nothing to do: no mouse, and nothing that GSAP pins.
      if (!hasMouse && !window.matchMedia(BIG_SCREEN).matches) return;
      const { gsap, ScrollTrigger } = await loadScrollTools();
      // A link such as "/#faq" was followed before the pinned sections made the page longer, so go there again.
      const target = window.location.hash && document.querySelector(window.location.hash);
      if (target && !isGone) {
        ScrollTrigger.refresh();
        target.scrollIntoView();
      }
      if (!hasMouse) return;
      const { default: Lenis } = await import("lenis");
      if (isGone) return;
      const lenis = new Lenis({ lerp: 0.12 });
      const step = (seconds: number) => lenis.raf(seconds * 1000);
      lenis.on("scroll", ScrollTrigger.update);
      gsap.ticker.add(step);
      gsap.ticker.lagSmoothing(0);
      undo = () => {
        gsap.ticker.remove(step);
        lenis.destroy();
      };
    }
    start();
    return () => {
      isGone = true;
      undo();
    };
  }, []);
  return null;
}
