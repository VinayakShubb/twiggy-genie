/** Animations that follow the scrollbar, made with GSAP. */

import { useEffect, type RefObject } from "react";

/** Only big screens get pinned sections, and never for people who asked their device for less motion. */
export const BIG_SCREEN = "(min-width: 1024px) and (prefers-reduced-motion: no-preference)";
export const SMALL_SCREEN = "(max-width: 1023.9px) and (prefers-reduced-motion: no-preference)";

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
/** Sets up the animations of one section. Text such as ".phone" only finds elements inside that section. */
export type BuildStory = (gsap: Gsap, section: HTMLElement) => void;

/** Runs `build` while the screen matches `query`. GSAP undoes everything when it stops matching or the page closes. */
export function useScrollStory(section: RefObject<HTMLElement | null>, query: string, build: BuildStory) {
  useEffect(() => {
    let isGone = false;
    let undo = () => {};
    loadScrollTools().then(({ gsap }) => {
      if (isGone || !section.current) return;
      const media = gsap.matchMedia(section.current);
      media.add(query, () => build(gsap, section.current!));
      undo = () => media.revert();
    });
    return () => {
      isGone = true;
      undo();
    };
  }, [section, query, build]);
}
