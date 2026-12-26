"use client";

import { animate, useInView, useReducedMotion } from "motion/react";
import Image from "next/image";
import { useEffect, useRef } from "react";
import { CITIES, CUISINES, DISH_COUNT, RESTAURANT_COUNT } from "@/lib/site";
import { Reveal } from "./Reveal";

/** How much there is to choose from, and a moving row with every cuisine. */
export function MenuInNumbers() {
  return (
    <section className="flex flex-col gap-10 py-16 lg:py-24">
      <Reveal className="site-width">
        <h2 className="max-w-5xl font-display text-[1.75rem] leading-[1.3] font-semibold tracking-tight sm:text-4xl sm:leading-[1.3] lg:text-5xl lg:leading-[1.3]">
          <Counter to={DISH_COUNT} /> dishes from <Counter to={RESTAURANT_COUNT} /> restaurants in <Counter to={CITIES.length} /> cities. You only
          say what you feel like.
        </h2>
      </Reveal>
      <div className="marquee">
        <ul className="marquee-track">
          {CUISINES.map((cuisine) => (
            <CuisinePill key={cuisine.name} {...cuisine} />
          ))}
          {/* The same row again. When the first one has left the screen the movement starts over, and nobody can see it. */}
          {[1, 2, 3].flatMap((copy) =>
            CUISINES.map((cuisine) => <CuisinePill key={`${cuisine.name} ${copy}`} {...cuisine} isCopy />),
          )}
        </ul>
      </div>
    </section>
  );
}

function CuisinePill({ name, picture, isCopy = false }: { name: string; picture: string; isCopy?: boolean }) {
  return (
    <li aria-hidden={isCopy} className="glass flex shrink-0 items-center gap-3 rounded-full py-2 pr-6 pl-2">
      <Image src={picture} alt="" width={112} height={112} unoptimized className="size-12 rounded-full object-cover sm:size-14" />
      <span className="text-lg font-semibold whitespace-nowrap">{name}</span>
    </li>
  );
}

/** A number that counts up once. The final number keeps the room, so the words around it stand still. */
function Counter({ to }: { to: number }) {
  const label = useRef<HTMLSpanElement>(null);
  const isVisible = useInView(label, { once: true });
  const wantsLessMotion = useReducedMotion();

  useEffect(() => {
    if (!isVisible || wantsLessMotion) return;
    // Kept here, because the label is already gone when someone leaves the page while it counts.
    const text = label.current!;
    const counting = animate(0, to, {
      duration: 1.4,
      ease: [0.16, 1, 0.3, 1],
      onUpdate: (value) => (text.textContent = Math.round(value).toLocaleString("en-IN")),
    });
    return () => counting.stop();
  }, [isVisible, wantsLessMotion, to]);

  const finalNumber = to.toLocaleString("en-IN");
  return (
    <span className="relative inline-block text-warm tabular-nums">
      <span className="invisible">{finalNumber}</span>
      <span ref={label} aria-hidden="true" className="absolute inset-0 text-center">
        {finalNumber}
      </span>
      <span className="sr-only">{finalNumber}</span>
    </span>
  );
}
