"use client";

import { useInView } from "motion/react";
import Image from "next/image";
import { useRef } from "react";
import { Genie } from "@/components/Genie";
import type { Feeling } from "@/lib/genieFace";
import type { Mood } from "@/lib/moods";

type Props = { mood: Mood; feeling: Feeling; className?: string; /** For the Genie at the top of the page. */ isUrgent?: boolean };

/**
 * The same Genie as in the app. It redraws 60 times a second, so it only lives while it is on the screen.
 * A still picture of its body keeps the place until then.
 */
export function LiveGenie({ mood, feeling, className = "", isUrgent = false }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const isVisible = useInView(box, { margin: "100px" });
  return (
    <div ref={box} className={`aspect-[300/270] ${className}`}>
      {isVisible ? (
        <Genie mood={mood} feeling={feeling} className="size-full" />
      ) : (
        <Image src={mood.body} alt="" width={900} height={810} unoptimized loading={isUrgent ? "eager" : "lazy"} fetchPriority={isUrgent ? "high" : "auto"} className="h-auto w-full" />
      )}
    </div>
  );
}
