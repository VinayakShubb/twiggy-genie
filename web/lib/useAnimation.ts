"use client";

import { useEffect, useLayoutEffect, useRef } from "react";

/** Longest step in seconds. After switching tabs the gap is huge, and one giant step would look like a jump. */
const LONGEST_STEP = 0.05;

/**
 * Call `draw` before every screen refresh, with the total time and the time since the last call, in seconds.
 * For people who asked for less motion the total time stands still, so nothing moves on its own.
 */
export function useAnimation(draw: (time: number, step: number) => void) {
  const latestDraw = useRef(draw);
  useEffect(() => {
    latestDraw.current = draw;
  });

  // A layout effect stops the frames before the drawing is removed. A normal effect stops one frame too late.
  useLayoutEffect(() => {
    const wantsLessMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let time = 0;
    let previous = performance.now();
    let request = requestAnimationFrame(function drawNext(now) {
      const step = Math.min((now - previous) / 1000, LONGEST_STEP);
      previous = now;
      if (!wantsLessMotion.matches) time += step;
      latestDraw.current(time, step);
      request = requestAnimationFrame(drawNext);
    });
    return () => cancelAnimationFrame(request);
  }, []);
}

/** Move part of the way from one number to another. A higher speed gets there sooner, on fast and slow screens alike. */
export function moveTowards(current: number, target: number, speed: number, step: number): number {
  return current + (target - current) * (1 - Math.exp(-speed * step));
}
