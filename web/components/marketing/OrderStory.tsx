"use client";

import Image from "next/image";
import { useCallback, useRef, useState } from "react";
import { DeliveryMap } from "@/components/DeliveryMap";
import { Icon } from "@/components/Icons";
import { OrderTimeline } from "@/components/OrderTimeline";
import { formatPrice } from "@/lib/format";
import { MOODS } from "@/lib/moods";
import { BIG_SCREEN, inRoom, SMALL_SCREEN, useScrollStory, type BuildStory, type Gsap } from "@/lib/scroll";
import type { Order, OrderStatus } from "@/lib/types";
import { LiveGenie } from "./LiveGenie";
import { ChatScreen, Phone, TypingDots, UserBubble } from "./Phone";

/** One line for each part of the order. */
const STEPS = [
  "Say it like you’d say it to a friend.",
  "It already knows you’re Jain.",
  "You see the total first.",
  "No haan, no order.",
  "Then it’s on its way.",
];

const REQUEST = "kuch spicy chahiye, under ₹300";

/** A real order, placed with Genie by a Jain user in Pune who is allergic to peanuts. */
const ORDER: Omit<Order, "status" | "timeline"> = {
  id: "story",
  restaurant_name: "Coastal Kitchen 113",
  items: [{ dish_id: "D2815", name: "Paneer Butter Masala", quantity: 1, price: 228, line_total: 228 }],
  total: 228,
  deliver_to: "City centre, Pune",
  placed_at: "2026-12-26T20:47:00+05:30",
  eta_remaining_minutes: 26,
};
const [DISH] = ORDER.items;

/** When the order reaches each status: the time on its clock, and the moment in the story (which lasts from 0 to 5). */
const STATUSES: { status: OrderStatus; at: string; moment: number }[] = [
  { status: "PLACED", at: "2026-12-26T20:47:00+05:30", moment: 0 },
  { status: "ACCEPTED", at: "2026-12-26T20:48:00+05:30", moment: 4.25 },
  { status: "PREPARING", at: "2026-12-26T20:50:00+05:30", moment: 4.4 },
  { status: "OUT_FOR_DELIVERY", at: "2026-12-26T21:01:00+05:30", moment: 4.55 },
  { status: "DELIVERED", at: "2026-12-26T21:13:00+05:30", moment: 4.8 },
];

/** How every step moves, unless it says otherwise. One second of the story is one step. */
const PACE = { defaults: { duration: 0.22, ease: "power2.out" } };

/**
 * One whole order, from the first message to the door. The scrollbar is the only clock: down plays it, up rewinds it.
 * On a phone the chat fills the screen, without a phone drawn around it. People who asked for less motion see the finished chat.
 */
export function OrderStory() {
  const section = useRef<HTMLElement>(null);
  const [reached, setReached] = useState(0);

  const buildPinned = useCallback<BuildStory>((gsap, root) => {
    const story = gsap.timeline({
      ...PACE,
      scrollTrigger: {
        trigger: root,
        start: "top top",
        end: "+=450%",
        pin: true,
        // GSAP leaves out the extra room by itself when the parent is a flex box, as it is here.
        pinSpacing: true,
        scrub: true,
        invalidateOnRefresh: true,
      },
    });
    // On the left: the line grows, and one step after another lights up.
    story.fromTo(".story-line", { scaleY: 0 }, { scaleY: 1, duration: 4, ease: "none" }, 0);
    gsap.utils.toArray<HTMLElement>(".story-step").forEach((step, index) => {
      const text = step.querySelector(".story-text");
      const [outline, fill] = step.querySelectorAll(".story-digit");
      if (index > 0) {
        story.fromTo(text, { opacity: 0.4, x: 0 }, { opacity: 1, x: 18 }, index);
        story.fromTo(outline, { opacity: 0.4 }, { opacity: 1 }, index);
        story.fromTo(fill, { opacity: 0 }, { opacity: 1 }, index);
      } else {
        gsap.set(text, { x: 18 });
      }
      if (index < STEPS.length - 1) {
        story.to(text, { opacity: 0.4, x: 0 }, index + 1);
        story.to([outline, fill], { opacity: 0.4 }, index + 1);
      }
    });
    addOrder(gsap, story, root, setReached);
  }, []);

  const buildOnPhone = useCallback<BuildStory>((gsap, root) => {
    // The chat grows to its full size while it comes up.
    const arriving = { trigger: root.parentElement, start: "top 85%", end: "top top", scrub: true };
    gsap.from(".phone", { scale: 0.8, y: 90, rotate: -5, ease: "none", scrollTrigger: arriving });
    const story = gsap.timeline({ ...PACE, scrollTrigger: { ...inRoom(root), invalidateOnRefresh: true } });
    // There is room for one step at a time. The line under it shows how far the story is.
    story.fromTo(".story-line", { scaleX: 0 }, { scaleX: 1, duration: 5, ease: "none" }, 0);
    gsap.utils.toArray<HTMLElement>(".story-step").forEach((step, index) => {
      if (index > 0) story.fromTo(step, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.16 }, index);
      if (index < STEPS.length - 1) story.to(step, { opacity: 0, y: -30, duration: 0.12, ease: "power2.in" }, index + 0.88);
    });
    addOrder(gsap, story, root, setReached);
  }, []);

  useScrollStory(section, BIG_SCREEN, buildPinned);
  useScrollStory(section, SMALL_SCREEN, buildOnPhone);

  const timeline = STATUSES.slice(0, reached + 1);
  const order: Order = { ...ORDER, status: STATUSES[reached].status, timeline };

  return (
    // The link to this section points at the frame around it, because the section itself moves while it is pinned.
    <div id="how-it-works" className="room" style={{ "--screens": 4.6 } as React.CSSProperties}>
      <section ref={section} className="story">
        <h2 className="sr-only">How an order with Genie works</h2>
        <ol className="story-steps">
          <li aria-hidden="true" className="story-line" />
          {STEPS.map((text, index) => (
            <li key={text} className="story-step">
              <span aria-hidden="true" className="story-number">
                <span className="story-digit">{index + 1}</span>
                <span className="story-digit story-fill">{index + 1}</span>
              </span>
              <span className="story-text">{text}</span>
            </li>
          ))}
        </ol>
        <Phone>
          <ChatScreen className="story-chat">
            <div className="relative flex flex-col gap-3">
              <UserBubble className="story-ask">
                {[...REQUEST].map((letter, index) => (
                  <span key={index} className="story-letter">
                    {letter}
                  </span>
                ))}
              </UserBubble>
              <div className="relative">
                <div className="story-dots absolute flex items-center gap-3 opacity-0">
                  <TypingDots />
                  Looking for dishes…
                </div>
                <p className="story-reply leading-relaxed">A tasty, spicy Paneer Butter Masala that’ll hit the spot!</p>
              </div>
              <div className="story-dish flex items-center gap-3">
                <Image src="/plates/paneer-butter-masala.webp" alt="" width={420} height={420} unoptimized className="size-14 rounded-full" />
                <span className="flex-1 leading-snug font-semibold">
                  {DISH.name}
                  <span className="block font-normal text-muted">{formatPrice(DISH.price)} · ★ 4.7</span>
                </span>
                <span className="story-tick grid size-7 place-items-center rounded-full bg-good text-white">
                  <Icon name="check" size={15} strokeWidth={3} />
                </span>
              </div>
              <p className="story-check text-sm leading-relaxed text-fresh">160 dishes hidden: 123 not Jain, 37 with peanuts.</p>
              <div className="story-total flex items-center justify-between gap-3 border-t border-white/16 pt-3">
                <span>
                  Total <b>{formatPrice(ORDER.total)}</b>
                </span>
                <span className="rounded-full bg-brand px-4 py-2 font-bold text-white">Place order</span>
              </div>
              <UserBubble className="story-yes">haan</UserBubble>
              <p className="story-placed leading-relaxed">Order placed! It should arrive in about 26 min.</p>
              <LiveGenie mood={MOODS[1]} feeling="happy" isStillOnPhones className="story-genie w-20" />
            </div>
          </ChatScreen>
          <div className="story-tracking phone-chat">
            <DeliveryMap status={order.status} restaurantName={ORDER.restaurant_name} />
            <div>
              <p className="font-display text-[1.25em] leading-tight font-semibold">
                {order.status === "DELIVERED" ? "Delivered. Enjoy your meal!" : `Arriving in about ${ORDER.eta_remaining_minutes} min`}
              </p>
              <p className="mt-1 text-muted">To {ORDER.deliver_to}</p>
            </div>
            <OrderTimeline order={order} />
          </div>
        </Phone>
        <div aria-hidden="true" className="story-food">
          <Image src="/plates/large/paneer-butter-masala.webp" alt="" width={576} height={576} unoptimized loading="lazy" className="story-plate" />
          <span className="story-price">{formatPrice(ORDER.total)}</span>
          <span className="story-haan">haan!</span>
          <Image src="/large/scooter.webp" alt="" width={430} height={429} unoptimized loading="lazy" className="story-scooter" />
        </div>
      </section>
    </div>
  );
}

/** What happens on the phone and next to it. It is the same on every screen, only the places differ (see globals.css). */
function addOrder(gsap: Gsap, story: ReturnType<Gsap["timeline"]>, root: HTMLElement, showStatus: (index: number) => void) {
  const hidden = { opacity: 0, y: 26 };
  // Setting the same value again does nothing, so this only redraws when the status changes.
  story.eventCallback("onUpdate", () => showStatus(STATUSES.findLastIndex(({ moment }) => story.time() >= moment)));

  // The chat grows, and Genie always stands under the last message.
  const genie = root.querySelector<HTMLElement>(".story-genie")!;
  const standUnder = (name: string) => () => {
    const row = root.querySelector<HTMLElement>(name)!;
    return row.offsetTop + row.offsetHeight + 8 - genie.offsetTop;
  };
  gsap.set(genie, { y: standUnder(".story-ask") });
  story
    .from(".story-ask", { opacity: 0, scale: 0.7, transformOrigin: "100% 100%" }, 0.05)
    .from(".story-letter", { opacity: 0, duration: 0.01, stagger: 0.016 }, 0.15)
    .fromTo(".story-dots", { opacity: 0 }, { opacity: 1 }, 0.72)
    .to(genie, { y: standUnder(".story-dots") }, 0.72)
    .to(".story-dots", { opacity: 0, duration: 0.1 }, 1)
    .from(".story-reply", hidden, 1.06)
    .from(".story-dish", hidden, 1.24)
    .to(genie, { y: standUnder(".story-dish") }, 1.06)
    .from(".story-tick", { scale: 0, duration: 0.14 }, 1.5)
    .from(".story-check", hidden, 1.56)
    .to(genie, { y: standUnder(".story-check") }, 1.56)
    .from(".story-total", hidden, 2.05)
    .to(genie, { y: standUnder(".story-total") }, 2.05)
    .from(".story-yes", { opacity: 0, scale: 0.7, transformOrigin: "100% 100%" }, 3.05)
    .to(genie, { y: standUnder(".story-yes") }, 3.05)
    .from(".story-placed", hidden, 3.4)
    .to(genie, { y: 0 }, 3.4)
    .to(".story-chat", { opacity: 0, scale: 0.96 }, 4)
    .fromTo(".story-tracking", { opacity: 0, y: 60 }, { opacity: 1, y: 0 }, 4);

  // The food, then the price over it, then the word that matters, then the scooter.
  story
    .from(".story-plate", { xPercent: 110, rotate: 150, duration: 0.7 }, 0.95)
    .to(".story-plate", { rotate: -40, duration: 2.2, ease: "none" }, 1.65)
    .fromTo(".story-price", { opacity: 0, y: 90 }, { opacity: 1, y: 0 }, 2.05)
    .to(".story-price", { opacity: 0, y: -90 }, 2.95)
    .fromTo(".story-haan", { opacity: 0, scale: 0.5, rotate: -14 }, { opacity: 1, scale: 1, rotate: -6, duration: 0.16 }, 3.08)
    .to(".story-haan", { opacity: 0, y: -90 }, 3.85)
    .to(".story-plate", { xPercent: 120, rotate: 60, duration: 0.4, ease: "power2.in" }, 3.8)
    .fromTo(".story-scooter", { xPercent: 130, opacity: 1 }, { xPercent: -8, duration: 0.6 }, 4.1)
    // Nothing moves at the end, so the last picture can be read before the page goes on.
    .to({}, { duration: 0.15 }, 5);
}
