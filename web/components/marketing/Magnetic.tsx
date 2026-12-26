"use client";

import { useSpring } from "motion/react";
import * as m from "motion/react-m";

/** How far the content follows the mouse: 0.3 is a third of the way. */
const PULL = 0.3;
const SPRING = { stiffness: 220, damping: 16 };

/** Pulls a button a little towards the mouse, and lets it spring back. */
export function Magnetic({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  const x = useSpring(0, SPRING);
  const y = useSpring(0, SPRING);

  function pull(event: React.PointerEvent<HTMLElement>) {
    if (event.pointerType !== "mouse") return;
    const box = event.currentTarget.getBoundingClientRect();
    x.set((event.clientX - box.x - box.width / 2) * PULL);
    y.set((event.clientY - box.y - box.height / 2) * PULL);
  }
  function letGo() {
    x.set(0);
    y.set(0);
  }

  return (
    // The padding is part of the magnet, so it already pulls just before the mouse touches the button.
    <div onPointerMove={pull} onPointerLeave={letGo} className={`-m-5 w-fit p-5 ${className}`}>
      <m.div style={{ x, y }}>{children}</m.div>
    </div>
  );
}
