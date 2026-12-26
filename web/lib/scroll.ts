/** Animations that follow the scrollbar, made with GSAP. */

import { useEffect, type RefObject } from "react";

/**
 * Both are off for people who asked their device for less motion. On big screens GSAP holds a section in place.
 * On phones the styles do that ("room" in globals.css), because it stays smooth there. A phone held sideways, or a very short one, is too low for it.
 */
export const BIG_SCREEN = "(min-width: 1024px) and (prefers-reduced-motion: no-preference)";
export const SMALL_SCREEN = "(max-width: 1023.9px) and (min-height: 540px) and (prefers-reduced-motion: no-preference)";

/** Waits until the page has finished loading. */
export function waitForPage(): Promise<unknown> {
  if (document.readyState === "complete") return Promise.resolve();
  return new Promise((resolve) => window.addEventListener("load", resolve, { once: true }));
}

/** GSAP is only fetched once the page is ready, so it never slows down the first screen. */
export async function loadScrollTools() {
  await waitForPage();
  const [{ gsap }, { ScrollTrigger }] = await Promise.all([import("gsap"), import("gsap/ScrollTrigger")]);
  gsap.registerPlugin(ScrollTrigger);
  return { gsap, ScrollTrigger };
}

export type Gsap = Awaited<ReturnType<typeof loadScrollTools>>["gsap"];
/**
 * On phones: runs a story while its room passes by. It follows the finger with a tiny delay, which hides small jumps.
 * It already begins while the section is on its way up, so that no scene arrives empty.
 */
export const inRoom = (section: HTMLElement) => ({ trigger: section.parentElement, start: "top 45%", end: "bottom bottom", scrub: 0.4 });

/** Sets up the animations of one section. Text such as ".phone" only finds elements inside that section. */
export type BuildStory = (gsap: Gsap, section: HTMLElement) => void;

/** Waits until `element` is less than one and a half screens away. */
export function waitUntilNear(element: Element): Promise<void> {
  return new Promise((resolve) => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        observer.disconnect();
        resolve();
      },
      { rootMargin: "150% 0px" },
    );
    observer.observe(element);
  });
}

/**
 * Runs `build` while the screen matches `query`. GSAP undoes everything when it stops matching or the page closes.
 * On a big screen all sections are set up at once, because pinning one makes the page longer for the ones below it.
 * On phones the styles already give every section its final height, so each one waits until it is near, and the page opens faster.
 */
export function useScrollStory(section: RefObject<HTMLElement | null>, query: string, build: BuildStory) {
  useEffect(() => {
    const screen = window.matchMedia(query);
    let isStarted = false;
    let isGone = false;
    let undo = () => {};
    async function start() {
      if (isStarted || !screen.matches) return;
      isStarted = true;
      if (query !== BIG_SCREEN) await waitUntilNear(section.current!);
      const { gsap } = await loadScrollTools();
      if (isGone || !section.current) return;
      const media = gsap.matchMedia(section.current);
      media.add(query, () => build(gsap, section.current!));
      undo = () => media.revert();
    }
    start();
    // A tablet that is turned, or a window that is made larger, can start to match later.
    screen.addEventListener("change", start);
    return () => {
      isGone = true;
      screen.removeEventListener("change", start);
      undo();
    };
  }, [section, query, build]);
}
