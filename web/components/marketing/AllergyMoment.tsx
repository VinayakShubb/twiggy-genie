"use client";

import Image from "next/image";
import { useCallback, useRef } from "react";
import { formatPrice } from "@/lib/format";
import { BIG_SCREEN, inRoom, SMALL_SCREEN, useScrollStory, type BuildStory, type Gsap } from "@/lib/scroll";
import { Scribble } from "./Doodles";

/** Dishes from the same menu as the bhel puri (Urban Co 37 in Bengaluru) that don't list peanuts. */
const SAFE_DISHES = [
  { name: "Pani Puri", price: 170, photo: "pani-puri" },
  { name: "Pav Bhaji", price: 136, photo: "pav-bhaji" },
  { name: "Kathi Roll", price: 136, photo: "chicken-kathi-roll" },
];

/** A dish with peanuts comes in, is stopped hard, falls away, and three dishes without peanuts take its place. */
export function AllergyMoment() {
  const section = useRef<HTMLElement>(null);

  const buildPinned = useCallback<BuildStory>((gsap, root) => {
    addScenes(
      gsap.timeline({
        scrollTrigger: { trigger: root, start: "top top", end: "+=220%", pin: true, pinSpacing: true, scrub: true },
      }),
    );
  }, []);
  const buildOnPhone = useCallback<BuildStory>((gsap, root) => {
    // It starts earlier than the other rooms, so that the dish is already there when the section stands still.
    addScenes(gsap.timeline({ scrollTrigger: { ...inRoom(root), start: "top 75%" } }));
  }, []);
  useScrollStory(section, BIG_SCREEN, buildPinned);
  useScrollStory(section, SMALL_SCREEN, buildOnPhone);

  return (
    <div className="room" style={{ "--screens": 3 } as React.CSSProperties}>
      <section ref={section} className="allergy">
        <h2 className="allergy-text">Tick “peanuts” once, and this bhel puri can’t get into your cart.</h2>
        <div className="allergy-stage">
          <div className="allergy-dish">
            <Image src="/large/bhel-puri.webp" alt="Bhel puri, which lists peanuts" width={774} height={765} unoptimized loading="lazy" className="size-full object-cover" />
            <Scribble className="allergy-cross" />
          </div>
          <p lang="hi-Latn" className="allergy-no">
            Nahi.
          </p>
          <ul className="allergy-safe">
            {SAFE_DISHES.map(({ name, price, photo }) => (
              <li key={name}>
                <Image src={`/dishes/${photo}.webp`} alt="" width={640} height={640} unoptimized loading="lazy" className="aspect-square w-full rounded-full object-cover" />
                <p className="mt-3 text-center font-semibold lg:text-lg">
                  {name} <span className="font-normal whitespace-nowrap text-muted">{formatPrice(price)}</span>
                </p>
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}

function addScenes(story: ReturnType<Gsap["timeline"]>) {
  story
    .from(".allergy-dish", { xPercent: 190, rotate: 24, duration: 1, ease: "power3.in" })
    // The stop: a few short, hard knocks against something that doesn't give way.
    .to(".allergy-dish", { keyframes: { x: [0, -34, 26, -18, 10, 0], rotate: [-3, -7, 0, -5, -2, -3] }, duration: 0.45, ease: "none" })
    .from(".allergy-cross path", { strokeDashoffset: 1.1, duration: 0.3, ease: "power2.out" }, 1)
    .from(".allergy-no", { opacity: 0, scale: 1.7, duration: 0.14, ease: "power4.in" }, 1.05)
    .to({}, { duration: 0.5 })
    .to(".allergy-no", { opacity: 0, y: -60, duration: 0.3 }, "leave")
    .to(".allergy-dish", { yPercent: 170, rotate: -28, opacity: 0, duration: 0.6, ease: "power2.in" }, "leave")
    .from(".allergy-safe li", { x: 700, y: -160, rotate: 70, opacity: 0, duration: 0.7, stagger: 0.14, ease: "power3.out" }, "leave+=0.35")
    // A still moment at the end, to read the names.
    .to({}, { duration: 0.6 });
}
