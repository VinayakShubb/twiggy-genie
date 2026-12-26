"use client";

import { domAnimation, LazyMotion, MotionConfig } from "motion/react";

/**
 * Turns on animations for everything inside it. Only the small set of features is loaded, so phones download less.
 * People who asked their device for less motion get no movement, only soft fades.
 */
export function MotionSetup({ children }: { children: React.ReactNode }) {
  return (
    <LazyMotion features={domAnimation} strict>
      <MotionConfig reducedMotion="user">{children}</MotionConfig>
    </LazyMotion>
  );
}
