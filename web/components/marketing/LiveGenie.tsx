"use client";

import { useInView } from "motion/react";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { Genie } from "@/components/Genie";
import type { Feeling } from "@/lib/genieFace";
import { getStillPicture, type Mood } from "@/lib/moods";
import { waitForPage } from "@/lib/scroll";

type Props = {
  mood: Mood;
  feeling: Feeling;
  className?: string;
  /** For the Genie at the top of the page. */
  isUrgent?: boolean;
  /** Stays a picture on phones. A live Genie next to other animations makes scrolling slow there. */
  isStillOnPhones?: boolean;
};

/**
 * The same Genie as in the app. It redraws 60 times a second, so it only lives while it is on the screen
 * and after the page has loaded. Until then a still picture keeps its place, which opens much faster on phones.
 */
export function LiveGenie({ mood, feeling, className = "", isUrgent = false, isStillOnPhones = false }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const isVisible = useInView(box, { margin: "100px" });
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    if (!isVisible || isReady) return;
    if (isStillOnPhones && window.matchMedia("(max-width: 1023.9px)").matches) return;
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
  }, [isVisible, isReady, isStillOnPhones, mood]);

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
