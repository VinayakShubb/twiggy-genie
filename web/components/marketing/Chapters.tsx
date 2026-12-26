"use client";

import Image from "next/image";
import { useCallback, useRef, useState } from "react";
import { formatPrice } from "@/lib/format";
import { MOODS } from "@/lib/moods";
import { BIG_SCREEN, SMALL_SCREEN, useScrollStory, type BuildStory, type Gsap } from "@/lib/scroll";
import { CITIES, DISH_COUNT, RESTAURANT_COUNT } from "@/lib/site";
import { Scribble } from "./Doodles";
import { LiveGenie } from "./LiveGenie";
import { UserBubble } from "./Phone";

const CHAPTERS = [
  { title: "First came the food", text: "Every dish with its price, its spice and what’s hiding in it.", glow: "#8a5a12" },
  { title: "Then the rules", text: "No unsafe dish in the cart. No order without a yes.", glow: "#7a1f1a" },
  { title: "Genie learned to chat", text: "English, Hindi, Hinglish, and changing your mind halfway.", glow: "#3f2790" },
  { title: "Genie found its voice", text: "Now you can talk, and even interrupt.", glow: "#1d5a63" },
  { title: "Genie got a face", text: "Six moods, from starving to half asleep.", glow: "" },
];

/** Nine dishes around the bhel puri, which is stopped in the next chapter. */
const DISHES = ["masala-dosa", "dabeli", "kadai-paneer", "pani-puri", "bhel-puri", "veg-dum-biryani", "quinoa-salad", "pav-bhaji", "idli-sambar"];
const COUNTS = [
  { count: RESTAURANT_COUNT, text: "restaurants" },
  { count: DISH_COUNT, text: "dishes" },
  { count: CITIES.length, text: "cities" },
];
const DOSA_PRICE = 272;
const WAVE_BARS = Array.from({ length: 25 }, (_, index) => index);

/**
 * How Genie came to be, in five chapters. On a laptop the section stays in place while the chapters pass by.
 * On a phone they stand below each other and every picture plays once. Without motion everything is simply there.
 */
export function Chapters() {
  const section = useRef<HTMLElement>(null);
  const [moodIndex, setMoodIndex] = useState(0);

  const buildPinned = useCallback<BuildStory>((gsap, root) => {
    const find = gsap.utils.selector(root);
    const words = find(".chapter-words");
    const pictures = find(".chapter-picture");
    const lights = find(".chapters-light");
    const story = gsap.timeline({
      defaults: { duration: 0.28, ease: "power2.inOut" },
      scrollTrigger: { trigger: root, start: "top top", end: "+=520%", pin: true, pinSpacing: true, scrub: true, invalidateOnRefresh: true },
    });
    const last = CHAPTERS.length - 1;

    // The list of titles slides up. The active one is large, its neighbours are small and dim, and the rest is hidden.
    const getPlace = (index: number, active: number) => {
      const steps = index - active;
      if (steps === 0) return { yPercent: -50, scale: 1, opacity: 1 };
      return { yPercent: -50 + (steps < 0 ? steps * 68 : steps * 78), scale: 0.4, opacity: Math.abs(steps) === 1 ? 0.45 : 0 };
    };
    words.forEach((element, index) => {
      gsap.set(element, getPlace(index, 0));
      for (let active = 1; active <= last; active++) story.to(element, getPlace(index, active), active - 0.14);
      const line = element.querySelector(".chapter-text > span");
      if (index > 0) story.from(line, { yPercent: 110, duration: 0.2, ease: "power3.out" }, index + 0.12);
      if (index < last) story.to(line, { yPercent: -110, duration: 0.12 }, index + 0.86);
    });

    // The pictures: each one shrinks away while the next one grows out of the same spot.
    const addScene = [addFood, addRules, addChat, addVoice, addFace];
    pictures.forEach((picture, index) => {
      if (index > 0) story.from(picture, { opacity: 0, scale: index === 1 ? 0.33 : 0.7, duration: 0.2 }, index - 0.08);
      const scene = addScene[index](gsap, picture, setMoodIndex);
      if (index > 0) story.add(scene.timeScale(scene.duration() / 0.7), index + 0.1);
      // The first dishes already come in while the section is on its way up. Otherwise it would arrive half empty.
      else gsap.timeline({ scrollTrigger: { trigger: root, start: "top 60%", end: "+=95%", scrub: true } }).add(scene);
      if (index < last) story.to(picture, { opacity: 0, scale: index === 0 ? 1.1 : 0.7, duration: 0.14 }, index + 0.88);
    });

    // The line between them, the counter in the corner and the light behind everything.
    story.fromTo(".chapters-line line", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: last, ease: "none" }, 0);
    story.fromTo(".chapters-head", { y: 0 }, { y: () => find(".chapters-rail")[0].offsetHeight, duration: last, ease: "none" }, 0);
    find(".chapter-dot").forEach((dot, index) => {
      addPulse(gsap, story, dot, index);
      if (index > 0) story.to(".chapters-digits", { yPercent: -20 * index, duration: 0.16 }, index - 0.08);
    });
    lights.forEach((light, index) => {
      if (index > 0) story.from(light, { opacity: 0, x: 260 }, index - 0.14);
      if (index < last) story.to(light, { opacity: 0, x: -260 }, index + 0.86);
    });
    story.to({}, { duration: 0.1 }, last + 0.9);
  }, []);

  const buildStacked = useCallback<BuildStory>((gsap, root) => {
    const list = root.querySelector<HTMLElement>(".chapters-list")!;
    const scrub = { trigger: list, start: "top 55%", end: "bottom 75%", scrub: true };
    gsap.fromTo(".chapters-line line", { strokeDashoffset: 1 }, { strokeDashoffset: 0, ease: "none", scrollTrigger: scrub });
    gsap.fromTo(".chapters-head", { y: 0 }, { y: () => list.offsetHeight, ease: "none", scrollTrigger: { ...scrub, invalidateOnRefresh: true } });
    const addScene = [addFood, addRules, addChat, addVoice, addFace];
    root.querySelectorAll<HTMLElement>(".chapter").forEach((chapter, index) => {
      const picture = chapter.querySelector<HTMLElement>(".chapter-picture")!;
      gsap.timeline({ scrollTrigger: { trigger: picture, start: "top 65%" } }).add(addScene[index](gsap, picture, setMoodIndex));
      const words = gsap.timeline({ scrollTrigger: { trigger: chapter.querySelector(".chapter-words"), start: "top 60%" } });
      words.from(chapter.querySelector(".chapter-text > span"), { yPercent: 110, duration: 0.7, ease: "power3.out" });
      addPulse(gsap, words, chapter.querySelector<HTMLElement>(".chapter-dot")!, 0, 4);
    });
  }, []);

  useScrollStory(section, BIG_SCREEN, buildPinned);
  useScrollStory(section, SMALL_SCREEN, buildStacked);
  const mood = MOODS[moodIndex];

  return (
    <section ref={section} className="chapters">
      <div aria-hidden="true" className="chapters-lights">
        {CHAPTERS.map(({ title, glow }, index) => (
          // The last light takes the colour of the mood that Genie is in.
          <span key={title} style={{ ...getPlaceStyle(index), color: glow || `rgb(${mood.glow.join(" ")})` }} className="chapters-light" />
        ))}
      </div>
      <h2 className="chapters-title">How Genie came to be</h2>
      <div className="chapters-body">
        <div aria-hidden="true" className="chapters-rail">
          <svg viewBox="0 0 4 100" preserveAspectRatio="none" className="chapters-line">
            <line x1="2" y1="0" x2="2" y2="100" pathLength={1} strokeDasharray={1} stroke="currentColor" strokeWidth="2" />
          </svg>
          <span className="chapters-head" />
        </div>
        <ol className="chapters-list">
          {CHAPTERS.map(({ title, text }, index) => (
            <li key={title} className="chapter">
              <span aria-hidden="true" style={getPlaceStyle(index)} className="chapter-dot">
                <span className="chapter-fill" />
                <span className="chapter-ring" />
              </span>
              <div className="chapter-picture">
                {index === 0 && <FoodPictures />}
                {index === 1 && <RulesPicture />}
                {index === 2 && <ChatPicture />}
                {index === 3 && <VoicePicture />}
                {index === 4 && (
                  <div aria-hidden="true" className="grid justify-items-center">
                    <LiveGenie mood={mood} feeling={mood.feeling} className="w-full" />
                    <p className="mt-2 font-display text-3xl font-semibold tracking-tight lg:text-5xl">{mood.name}</p>
                  </div>
                )}
              </div>
              <div className="chapter-words">
                <span aria-hidden="true" className="chapter-number">
                  0{index + 1}
                </span>
                <h3 className="chapter-name">{title}</h3>
                <p className="chapter-text">
                  <span>{text}</span>
                </p>
              </div>
            </li>
          ))}
        </ol>
      </div>
      <p aria-hidden="true" className="chapters-counter">
        0
        <span className="chapters-window">
          <span className="chapters-digits">
            {CHAPTERS.map((chapter, index) => (
              <span key={chapter.title}>{index + 1}</span>
            ))}
          </span>
        </span>
        {" / "}0{CHAPTERS.length}
      </p>
    </section>
  );
}

/** How far down the line a chapter stands, from 0 to 1. The styles read it. */
function getPlaceStyle(index: number) {
  return { "--place": index / (CHAPTERS.length - 1) } as React.CSSProperties;
}

function FoodPictures() {
  return (
    <div>
      <div className="grid grid-cols-3 gap-2 lg:gap-3">
        {DISHES.map((dish) => (
          <Image key={dish} src={`/dishes/${dish}.webp`} alt="" width={640} height={640} unoptimized loading="lazy" className="food-tile aspect-square object-cover" />
        ))}
      </div>
      <p className="mt-5 text-center font-semibold tabular-nums lg:text-xl">
        {COUNTS.map(({ count, text }, index) => (
          <span key={text} className="whitespace-nowrap">
            {index > 0 && " · "}
            <span className="food-count">{count.toLocaleString("en-IN")}</span> {text}
          </span>
        ))}
      </p>
    </div>
  );
}

function RulesPicture() {
  return (
    <div className="grid justify-items-center gap-6">
      <div className="rules-dish relative w-4/5">
        <Image src="/large/bhel-puri.webp" alt="Bhel puri with peanuts, crossed out" width={774} height={765} unoptimized loading="lazy" className="aspect-square w-full object-cover" />
        <Scribble className="rules-cross absolute inset-[8%] size-[84%] overflow-visible text-[#ff4a3d]" />
      </div>
      <span aria-hidden="true" className="rules-yes rounded-full bg-brand px-9 py-3.5 text-2xl font-bold text-white">
        yes?
      </span>
    </div>
  );
}

function ChatPicture() {
  return (
    <div aria-hidden="true" className="flex w-full flex-col gap-4 text-lg lg:text-2xl">
      {["something crispy for breakfast", "arre, dosa hi de do"].map((text) => (
        <UserBubble key={text} className="chat-bubble lg:px-6 lg:py-3.5">
          {[...text].map((letter, index) => (
            <span key={index} className="chat-letter">
              {letter}
            </span>
          ))}
        </UserBubble>
      ))}
      <div className="chat-dish flex items-center gap-5">
        <Image src="/plates/mysore-masala-dosa.webp" alt="" width={420} height={420} unoptimized loading="lazy" className="size-24 rounded-full lg:size-32" />
        <span className="font-semibold">
          Mysore Masala Dosa
          <span className="mt-1 grid overflow-clip text-warm tabular-nums">
            {[1, 2].map((quantity) => (
              <span key={quantity} className={`chat-quantity col-start-1 row-start-1 ${quantity === 1 ? "opacity-0" : ""}`}>
                {quantity} × {formatPrice(DOSA_PRICE)} = {formatPrice(quantity * DOSA_PRICE)}
              </span>
            ))}
          </span>
        </span>
      </div>
      <UserBubble className="chat-bubble lg:px-6 lg:py-3.5">
        {[..."make it two"].map((letter, index) => (
          <span key={index} className="chat-letter">
            {letter}
          </span>
        ))}
      </UserBubble>
    </div>
  );
}

function VoicePicture() {
  return (
    <div aria-hidden="true" className="flex h-56 items-center justify-between lg:h-80">
      {WAVE_BARS.map((bar) => (
        <span key={bar} style={{ transform: `scaleY(${getWave(bar, 0.3)})` }} className="wave-bar relative h-full w-[2.2%] rounded-full bg-accent">
          <span className="wave-user absolute inset-0 rounded-full bg-warm opacity-0" />
        </span>
      ))}
    </div>
  );
}

/** The height of one bar of the sound wave, from 0 to 1. `moment` goes from 0 to 1 through the chapter. */
function getWave(bar: number, moment: number): number {
  // High in the middle, low at both ends.
  const shape = Math.sin(((bar + 1) / (WAVE_BARS.length + 1)) * Math.PI);
  const wobble = Math.abs(Math.sin(bar * 0.9 + moment * 26) * Math.cos(bar * 0.37 - moment * 17));
  // At 0.6 the user interrupts: Genie goes quiet at once, and then the other voice begins.
  const loudness = Math.min(1, Math.abs(moment - 0.6) * 9);
  return 0.05 + 0.95 * shape * (0.25 + 0.75 * wobble) * loudness;
}

/** What happens in each picture. The numbers are seconds on a phone. On a laptop the scrollbar decides the speed. */
type AddScene = (gsap: Gsap, picture: HTMLElement, showMood: (index: number) => void) => ReturnType<Gsap["timeline"]>;

const addFood: AddScene = (gsap, picture) => {
  const find = gsap.utils.selector(picture);
  const scene = gsap.timeline();
  find(".food-tile").forEach((tile, index) => {
    // Every tile comes from its own side: the left column from the left, the top row from above, and so on.
    const from = { x: ((index % 3) - 1) * 420 + 120, y: (Math.floor(index / 3) - 1) * 420 - 90, rotate: (index - 4) * 16 };
    scene.from(tile, { ...from, opacity: 0, duration: 1, ease: "power3.out" }, index * 0.07);
  });
  const progress = { value: 0 };
  const labels = find(".food-count");
  scene.to(
    progress,
    {
      value: 1,
      duration: 1.5,
      ease: "power1.out",
      onUpdate: () => labels.forEach((label, index) => (label.textContent = Math.round(COUNTS[index].count * progress.value).toLocaleString("en-IN"))),
    },
    0.2,
  );
  return scene;
};

const addRules: AddScene = (gsap, picture) => {
  const find = gsap.utils.selector(picture);
  return gsap
    .timeline()
    .from(find(".rules-dish"), { y: -300, rotate: -20, duration: 0.5, ease: "power3.in" })
    .from(find(".rules-dish"), { opacity: 0, duration: 0.15 }, 0)
    .to(find(".rules-dish"), { keyframes: { x: [0, -30, 24, -16, 9, 0] }, duration: 0.45, ease: "none" })
    .from(find(".rules-cross path"), { strokeDashoffset: 1.1, duration: 0.3 }, 0.5)
    .from(find(".rules-yes"), { opacity: 0, scale: 0.4, duration: 0.4, ease: "back.out(2)" }, 1.4);
};

const addChat: AddScene = (gsap, picture) => {
  const find = gsap.utils.selector(picture);
  const scene = gsap.timeline();
  const bubbles = find(".chat-bubble");
  const say = (index: number, at: number) => {
    scene.from(bubbles[index], { opacity: 0, scale: 0.7, transformOrigin: "100% 100%", duration: 0.25 }, at);
    scene.from(bubbles[index].querySelectorAll(".chat-letter"), { opacity: 0, duration: 0.01, stagger: 0.028 }, at + 0.15);
  };
  const [one, two] = find(".chat-quantity");
  say(0, 0);
  say(1, 1.2);
  scene.from(find(".chat-dish"), { opacity: 0, x: 120, duration: 0.45, ease: "power3.out" }, 2.1);
  say(2, 2.8);
  scene.fromTo(one, { opacity: 1, yPercent: 0 }, { opacity: 0, yPercent: -100, duration: 0.25 }, 3.5);
  scene.fromTo(two, { opacity: 0, yPercent: 100 }, { opacity: 1, yPercent: 0, duration: 0.25 }, 3.5);
  return scene;
};

const addVoice: AddScene = (gsap, picture) => {
  const find = gsap.utils.selector(picture);
  const bars = find(".wave-bar");
  const clock = { moment: 0 };
  const draw = () => bars.forEach((bar, index) => gsap.set(bar, { scaleY: getWave(index, clock.moment) }));
  return gsap
    .timeline()
    .to(clock, { moment: 1, duration: 4, ease: "none", onUpdate: draw })
    .to(find(".wave-user"), { opacity: 1, duration: 0.1 }, 2.4);
};

const addFace: AddScene = (gsap, _picture, showMood) => {
  const progress = { value: 0 };
  // Setting the same mood again does nothing, so this only redraws when the mood changes.
  const show = () => showMood(Math.min(MOODS.length - 1, Math.floor(progress.value)));
  return gsap.timeline().to(progress, { value: MOODS.length, duration: 7, ease: "none", onUpdate: show });
};

/** A milestone: its dot fills, grows, and sends out one ring. */
function addPulse(gsap: Gsap, story: ReturnType<Gsap["timeline"]>, dot: HTMLElement, at: number, slower = 1) {
  const duration = 0.12 * slower;
  story
    .from(dot.querySelector(".chapter-fill"), { opacity: 0, scale: 0.2, duration }, at)
    .fromTo(dot, { scale: 0.7 }, { scale: 1, duration }, at)
    .fromTo(dot.querySelector(".chapter-ring"), { opacity: 0.9, scale: 0.6 }, { opacity: 0, scale: 4, duration: duration * 2.4, ease: "power2.out" }, at);
}
