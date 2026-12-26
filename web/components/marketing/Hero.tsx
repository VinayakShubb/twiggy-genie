"use client";

import { AnimatePresence, useInView, useReducedMotion, useScroll, useSpring, useTransform, type MotionValue } from "motion/react";
import * as m from "motion/react-m";
import Link from "next/link";
import { Suspense, useEffect, useRef, useState } from "react";
import { MOODS } from "@/lib/moods";
import { GenieButton } from "./GenieButton";
import { LiveGenie } from "./LiveGenie";
import { PlatePicture, type PlateName } from "./PlatePicture";

/** Plates further to the front are bigger and move more, which gives the picture its depth. */
const FLOATING_PLATES: { name: PlateName; depth: number; place: string; seconds: number }[] = [
  { name: "mysore-masala-dosa", depth: 38, place: "left-[-2%] top-[4%] w-[36%]", seconds: 7 },
  { name: "kadai-paneer", depth: 22, place: "right-[4%] top-[-2%] w-[27%]", seconds: 6 },
  { name: "paneer-tikka-salad", depth: 46, place: "right-[-7%] top-[42%] w-[33%]", seconds: 8 },
  { name: "pani-puri", depth: 30, place: "left-[1%] bottom-[2%] w-[27%]", seconds: 6.5 },
];

const REQUESTS = ["kuch spicy chahiye, under ₹300", "something light for lunch", "koi dessert, but no nuts"];
const REQUEST_SECONDS = 3.6;

/** The top of the home page: the promise on the left, and Genie among floating plates on the right. */
export function Hero() {
  return (
    <section className="site-width grid items-center gap-8 pt-8 pb-16 lg:min-h-[calc(100dvh-4.5rem)] lg:grid-cols-[1.05fr_1fr] lg:gap-6 lg:py-10">
      <div className="flex flex-col items-start gap-6">
        {/* The heading only moves and never fades, so it can be read from the first moment. */}
        <h1 className="animate-[lift_.8s_cubic-bezier(.16,1,.3,1)_both] font-display text-[2.6rem] leading-[1.04] font-bold tracking-tight text-balance sm:text-6xl xl:text-7xl">
          Hungry? Just <span className="text-warm">tell Genie.</span>
        </h1>
        <p className="max-w-[34rem] animate-[rise_.7s_.12s_both] text-lg leading-relaxed text-ink/85 sm:text-xl">
          Say what you feel like, in your own words. Genie finds the dish, fills your cart and orders once you say yes.
        </p>
        <div className="flex animate-[rise_.7s_.22s_both] flex-wrap gap-3">
          <GenieButton />
          <Link href="#how-it-works" className="button-glass">
            See how it works
          </Link>
        </div>
      </div>
      {/* On its own, so the buttons on the left work before the moving picture is ready. */}
      <Suspense>
        <Table />
      </Suspense>
    </section>
  );
}

/** Genie and the plates. Everything leans a little towards the mouse, and drifts apart while the visitor scrolls. */
function Table() {
  const wantsLessMotion = useReducedMotion();
  // From -1 at the left or top edge of the window to 1 at the other edge. The spring makes the movement soft.
  const pointerX = useSpring(0, { stiffness: 60, damping: 18 });
  const pointerY = useSpring(0, { stiffness: 60, damping: 18 });
  const { scrollY } = useScroll();

  useEffect(() => {
    if (wantsLessMotion) return;
    function follow(event: PointerEvent) {
      if (event.pointerType !== "mouse") return;
      pointerX.set((event.clientX / window.innerWidth) * 2 - 1);
      pointerY.set((event.clientY / window.innerHeight) * 2 - 1);
    }
    window.addEventListener("pointermove", follow);
    return () => window.removeEventListener("pointermove", follow);
  }, [wantsLessMotion, pointerX, pointerY]);

  return (
    <div className="relative mx-auto aspect-square w-[88%] max-w-[600px] lg:w-full">
      <div aria-hidden="true" className="absolute inset-[6%] rounded-full bg-[radial-gradient(closest-side,rgb(255_178_40/0.42),rgb(240_84_60/0.2)_58%,transparent)]" />
      {FLOATING_PLATES.map((item) => (
        <FloatingPlate key={item.name} {...item} pointerX={pointerX} pointerY={pointerY} scrollY={scrollY} />
      ))}
      <LiveGenie mood={MOODS[0]} feeling="happy" isUrgent className="absolute inset-x-[17%] bottom-[14%]" />
      <Requests />
    </div>
  );
}

type FloatingPlateProps = (typeof FLOATING_PLATES)[number] & Record<"pointerX" | "pointerY" | "scrollY", MotionValue<number>>;

function FloatingPlate({ name, depth, place, seconds, pointerX, pointerY, scrollY }: FloatingPlateProps) {
  const x = useTransform(pointerX, (value) => -value * depth);
  const y = useTransform(() => -pointerY.get() * depth - scrollY.get() * (depth / 260));
  return (
    <m.div style={{ x, y }} className={`absolute ${place}`}>
      <div style={{ animationDuration: `${seconds}s` }} className="floating">
        <PlatePicture name={name} isUrgent className="size-full" />
      </div>
    </m.div>
  );
}

/** A glass bubble with things people can say. It changes every few seconds while it is on the screen. */
function Requests() {
  const bubble = useRef<HTMLDivElement>(null);
  const isVisible = useInView(bubble);
  const wantsLessMotion = useReducedMotion();
  const [index, setIndex] = useState(0);

  useEffect(() => {
    if (!isVisible || wantsLessMotion) return;
    const timer = setInterval(() => setIndex((shown) => (shown + 1) % REQUESTS.length), REQUEST_SECONDS * 1000);
    return () => clearInterval(timer);
  }, [isVisible, wantsLessMotion]);

  return (
    <div ref={bubble} aria-hidden="true" className="glass glass-blur absolute inset-x-[8%] bottom-0 grid h-14 place-items-center overflow-hidden rounded-2xl sm:h-16">
      <AnimatePresence initial={false}>
        <m.p
          key={index}
          initial={{ opacity: 0, y: 22 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -22 }}
          transition={{ duration: 0.4 }}
          className="col-start-1 row-start-1 px-4 text-center font-medium sm:text-lg"
        >
          “{REQUESTS[index]}”
        </m.p>
      </AnimatePresence>
    </div>
  );
}
