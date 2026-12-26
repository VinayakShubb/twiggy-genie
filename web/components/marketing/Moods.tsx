"use client";

import Image from "next/image";
import { useCallback, useRef } from "react";
import { formatPrice } from "@/lib/format";
import { MOODS } from "@/lib/moods";
import { BIG_SCREEN, useScrollStory, waitUntilNear, type BuildStory } from "@/lib/scroll";
import { LiveGenie } from "./LiveGenie";

type Panel = {
  photo: string;
  line: string;
  /** A real dish with its price and restaurant. */
  dish: string;
  price: number;
  place: string;
  /** Width on a laptop, so that no two neighbours look alike. */
  width: string;
  /** Where the words go: the quiet part of the photo. */
  words: "top" | "bottom";
};

/** In the order of MOODS. */
const PANELS: Panel[] = [
  { photo: "chole-bhature", line: "Bhatura bigger than your face.", dish: "Chole Bhature", price: 228, place: "Dosa Junction 97, Bengaluru", width: "lg:w-[52vw]", words: "bottom" },
  { photo: "kadai-paneer", line: "Keep the dahi close.", dish: "Kadai Paneer", price: 272, place: "Dosa Co 25, Bengaluru", width: "lg:w-[64vw]", words: "top" },
  { photo: "gulab-jamun", line: "One is never the plan.", dish: "Gulab Jamun", price: 187, place: "Biryani Express 31, Bengaluru", width: "lg:w-[44vw]", words: "bottom" },
  { photo: "quinoa-salad", line: "For the day after the wedding.", dish: "Quinoa Salad", price: 270, place: "Green Express 30, Chennai", width: "lg:w-[52vw]", words: "bottom" },
  { photo: "veg-hakka-noodles", line: "1 am. Noodle mood. Urban Point is open till 2.", dish: "Veg Hakka Noodles", price: 231, place: "Urban Point 120, Chennai", width: "lg:w-[50vw]", words: "top" },
  { photo: "veg-dum-biryani", line: "One handi, four spoons, no manners.", dish: "Veg Dum Biryani", price: 231, place: "Masala Cafe 68, Mumbai", width: "lg:w-[66vw]", words: "bottom" },
];

/** The six moods as a strip of large photos. On a laptop scrolling down moves it sideways. On a phone people swipe small cards. */
export function Moods() {
  const section = useRef<HTMLElement>(null);

  const build = useCallback<BuildStory>((gsap, root) => {
    // The strip moves sideways, so the browser would only fetch a photo once its edge is already on the screen.
    waitUntilNear(root).then(() => root.querySelectorAll("img").forEach((photo) => (photo.loading = "eager")));

    const track = root.querySelector<HTMLElement>(".moods-track")!;
    const getDistance = () => track.scrollWidth - window.innerWidth;
    const slide = gsap.to(track, {
      x: () => -getDistance(),
      ease: "none",
      scrollTrigger: {
        trigger: root,
        start: "top top",
        end: () => `+=${getDistance()}`,
        pin: true,
        pinSpacing: true,
        scrub: true,
        invalidateOnRefresh: true,
      },
    });
    // Every photo moves a little slower than its frame, as if it hung behind a window.
    root.querySelectorAll<HTMLElement>(".mood-panel").forEach((panel) => {
      const passing = { trigger: panel, containerAnimation: slide, start: "left right", end: "right left", scrub: true };
      gsap.fromTo(panel.querySelector(".mood-photo"), { xPercent: -7 }, { xPercent: 7, ease: "none", scrollTrigger: passing });
    });
  }, []);
  useScrollStory(section, BIG_SCREEN, build);

  return (
    // The link to this section points at the frame around it, because the section itself moves while it is pinned.
    <div id="specialities">
      <section ref={section} className="moods">
        <div className="moods-track">
          <h2 lang="hi-Latn" className="moods-title">
            Kaisa mood hai?
          </h2>
          {/* Phones swipe this strip, and the keyboard has to be able to scroll it too. */}
          <div tabIndex={0} role="group" aria-label="Six moods with a dish for each" className="moods-strip">
            {PANELS.map(({ photo, line, dish, price, place, width, words }, index) => (
              <article key={photo} className={`mood-panel ${width}`}>
                <div className="mood-frame">
                  <Image src={`/large/${photo}.webp`} alt="" width={800} height={800} unoptimized loading="lazy" className="mood-photo" />
                </div>
                <div className={`mood-words ${words === "top" ? "mood-words-top" : ""}`}>
                  <LiveGenie mood={MOODS[index]} feeling={MOODS[index].feeling} isStillOnPhones className="mood-genie" />
                  <h3 className="mood-name">{MOODS[index].name}</h3>
                  <p className="mt-2 font-medium lg:mt-3 lg:text-xl">{line}</p>
                  <p className="mt-1 text-ink/75 max-lg:text-sm lg:text-ink/85">
                    {dish}, {formatPrice(price)}, {place}
                  </p>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
