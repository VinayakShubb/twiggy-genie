"use client";

import { useInView } from "motion/react";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { Genie } from "@/components/Genie";
import type { Feeling } from "@/lib/genieFace";
import { getStillPicture, type Mood } from "@/lib/moods";

type Props = { mood: Mood; feeling: Feeling; className?: string; /** For the Genie at the top of the page. */ isUrgent?: boolean };

/** Waits until the page has finished loading. */
function waitForPage(): Promise<unknown> {
  if (document.readyState === "complete") return Promise.resolve();
  return new Promise((resolve) => window.addEventListener("load", resolve, { once: true }));
}

/**
 * The same Genie as in the app. It redraws 60 times a second, so it only lives while it is on the screen
 * and after the page has loaded. Until then a still picture keeps its place, which opens much faster on phones.
 */
export function LiveGenie({ mood, feeling, className = "", isUrgent = false }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const isVisible = useInView(box, { margin: "100px" });
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    if (!isVisible || isReady) return;
    let isGone = false;
    async function wakeUp() {
      await waitForPage();
      // Load the body first. Otherwise Genie would disappear for a moment when it takes over from the picture.
      const body = new window.Image();
      body.src = mood.body;
      await body.decode().catch(() => {});
      if (!isGone) setIsReady(true);
    }
    wakeUp();
    return () => {
      isGone = true;
    };
  }, [isVisible, isReady, mood]);

  return (
    <div ref={box} className={`aspect-[300/270] ${className}`}>
      {isVisible && isReady ? (
        <Genie mood={mood} feeling={feeling} className="size-full" />
      ) : (
        <Image src={getStillPicture(mood)} alt="" width={900} height={810} unoptimized loading={isUrgent ? "eager" : "lazy"} fetchPriority={isUrgent ? "high" : "auto"} className="h-auto w-full" />
      )}
    </div>
  );
}
