"use client";

import { useCallback, useRef } from "react";
import { BIG_SCREEN, SMALL_SCREEN, useScrollStory, type BuildStory } from "@/lib/scroll";
import { CITIES, CUISINES, DISH_COUNT, RESTAURANT_COUNT } from "@/lib/site";

const COUNTS = [
  { count: RESTAURANT_COUNT, text: "restaurants" },
  { count: DISH_COUNT, text: "dishes" },
  { count: CUISINES.length, text: "cuisines" },
];

/** The six cities in very large letters. Each one lights up as it passes, while the counts next to them grow. */
export function Cities() {
  const section = useRef<HTMLElement>(null);

  const build = useCallback<BuildStory>((gsap, root) => {
    root.querySelectorAll<HTMLElement>(".city").forEach((city) => {
      // A city is lit while it crosses the middle of the screen. The small overlap hands the light to the next one.
      const overlap = () => city.offsetHeight * 0.3;
      const x = window.innerWidth * (window.innerWidth < 1024 ? 0.06 : 0.015);
      gsap
        .timeline({
          defaults: { ease: "none" },
          scrollTrigger: { trigger: city, start: () => `top center+=${overlap()}`, end: () => `bottom center-=${overlap()}`, scrub: true },
        })
        .fromTo(city, { opacity: 0.42, x: 0 }, { opacity: 1, x, duration: 0.35 })
        .to(city, { opacity: 0.42, x: 0, duration: 0.35 }, 0.65);
    });
    const list = { trigger: root.querySelector(".city-list"), start: "top 75%", end: "center center", scrub: true };
    root.querySelectorAll<HTMLElement>(".city-count").forEach((label, index) => {
      const number = { value: 0 };
      const show = () => (label.textContent = Math.round(number.value).toLocaleString("en-IN"));
      gsap.to(number, { value: COUNTS[index].count, ease: "none", onUpdate: show, scrollTrigger: list });
    });
  }, []);
  useScrollStory(section, BIG_SCREEN, build);
  useScrollStory(section, SMALL_SCREEN, build);

  return (
    <section ref={section} id="cities" className="site-width cities">
      <div>
        <h2 className="text-muted lg:text-xl">Twiggy is in</h2>
        <ul className="city-list">
          {CITIES.map((city) => (
            <li key={city} className="city">
              {city}
            </li>
          ))}
        </ul>
      </div>
      <dl className="city-counts">
        {COUNTS.map(({ count, text }) => (
          <div key={text} className="flex flex-col-reverse">
            <dt className="text-muted lg:text-lg">{text}</dt>
            <dd className="city-count font-display text-3xl font-bold tracking-tight text-warm tabular-nums lg:text-6xl">{count.toLocaleString("en-IN")}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
