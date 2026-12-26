"use client";

import * as m from "motion/react-m";

type Props = {
  children: React.ReactNode;
  /** Seconds to wait. Neighbours with a growing delay appear one after another. */
  delay?: number;
  className?: string;
};

/** Lifts its content into view the first time the visitor scrolls to it. */
export function Reveal({ children, delay = 0, className }: Props) {
  return (
    <m.div
      initial={{ opacity: 0, y: 28 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "0px 0px -80px" }}
      transition={{ duration: 0.6, delay, ease: [0.16, 1, 0.3, 1] }}
      className={className}
    >
      {children}
    </m.div>
  );
}
