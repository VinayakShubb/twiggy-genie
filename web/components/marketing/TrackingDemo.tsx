"use client";

import { useInView, useReducedMotion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import { DeliveryMap } from "@/components/DeliveryMap";
import { STATUS_NAMES } from "@/lib/format";
import type { OrderStatus } from "@/lib/types";

const STEPS: OrderStatus[] = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];
const STEP_SECONDS = 1.6;

/** The app's own delivery map, played once from the kitchen to the door. */
export function TrackingDemo() {
  const map = useRef<HTMLDivElement>(null);
  const isVisible = useInView(map, { amount: 0.6 });
  const wantsLessMotion = useReducedMotion();
  const [played, setPlayed] = useState(0);
  const step = wantsLessMotion ? STEPS.length - 1 : played;

  useEffect(() => {
    if (!isVisible || played === STEPS.length - 1) return;
    const timer = setTimeout(() => setPlayed(played + 1), STEP_SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [isVisible, played]);

  return (
    <div ref={map} className="flex flex-col gap-4">
      <div className="overflow-hidden rounded-2xl [&>svg]:h-52! [&>svg]:rounded-none! sm:[&>svg]:h-64!">
        <DeliveryMap status={STEPS[step]} restaurantName="Sweet Corner 85" />
      </div>
      <ol className="grid grid-cols-5 gap-1.5 text-[13px] leading-tight sm:gap-2.5 sm:text-[15px]">
        {STEPS.map((status, index) => (
          <li key={status} className={`transition-colors duration-500 ${index <= step ? "text-ink" : "text-muted"}`}>
            <span className={`mb-2 block h-1.5 rounded-full transition-colors duration-500 ${index <= step ? "bg-warm" : "bg-white/16"}`} />
            {STATUS_NAMES[status]}
          </li>
        ))}
      </ol>
    </div>
  );
}
