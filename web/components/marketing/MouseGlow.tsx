"use client";

import { useSpring } from "motion/react";
import * as m from "motion/react-m";
import { useEffect, useRef } from "react";

const SPRING = { stiffness: 50, damping: 20 };

/** A faint warm light that trails behind the mouse, like a lamp over a table. Its parent has to be positioned. */
export function MouseGlow() {
  const light = useRef<HTMLDivElement>(null);
  const x = useSpring(0, SPRING);
  const y = useSpring(0, SPRING);

  useEffect(() => {
    const parent = light.current!.parentElement!;
    function follow(event: PointerEvent) {
      if (event.pointerType !== "mouse") return;
      const box = parent.getBoundingClientRect();
      x.set(event.clientX - box.x);
      y.set(event.clientY - box.y);
      light.current!.style.opacity = "1";
    }
    parent.addEventListener("pointermove", follow);
    return () => parent.removeEventListener("pointermove", follow);
  }, [x, y]);

  return <m.div ref={light} aria-hidden="true" style={{ x, y, opacity: 0 }} className="mouse-glow" />;
}
