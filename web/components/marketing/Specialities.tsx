import Image from "next/image";
import { Receipt } from "@/components/Receipt";
import type { Order } from "@/lib/types";
import { Reveal } from "./Reveal";
import { TrackingDemo } from "./TrackingDemo";

/** A real order made with the app, so the bill shows how one looks. */
const SAMPLE_ORDER: Order = {
  id: "a53dcebf-5c80-4ade-9890-10f3f1a71595",
  status: "DELIVERED",
  restaurant_name: "Sweet Corner 85",
  items: [{ dish_id: "D2114", name: "Mysore Masala Dosa", quantity: 2, price: 272, line_total: 544 }],
  total: 544,
  deliver_to: "City centre, Bengaluru",
  placed_at: "2026-12-26T08:39:35Z",
  eta_remaining_minutes: 0,
  timeline: [],
};

const CHANGES = ["make it two", "something less spicy", "no gulab jamun, another dessert", "remove the dosa"];

/** What Genie can do, as glass tiles of different sizes. */
export function Specialities() {
  return (
    <section id="specialities" className="ambient site-width flex flex-col gap-10 py-16 lg:py-24">
      <Reveal>
        <h2 className="site-title max-w-3xl">Everything between hungry and fed</h2>
      </Reveal>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 lg:gap-5">
        <Reveal className="md:col-span-2">
          <Tile title="Follow your order to the door" text="Watch it go from placed to delivered, with every step on the map.">
            <TrackingDemo />
          </Tile>
        </Reveal>
        <Reveal delay={0.08} className="lg:row-span-2">
          <Tile title="Loved it? Order it again" text="Every finished order keeps its bill, with a button that fills your cart with the same dishes.">
            <div className="m-auto w-full max-w-xs rotate-2 transition-transform duration-500 group-hover:rotate-0">
              <Receipt order={SAMPLE_ORDER}>
                <span className="flex min-h-11 items-center justify-center rounded-xl border-2 border-[#26262b]/25 font-semibold">Order again</span>
              </Receipt>
            </div>
          </Tile>
        </Reveal>
        <Reveal>
          <Tile title="Stays in your budget" text="Name a limit and Genie keeps to it. You see the full total before you order, and there is no delivery fee.">
            <Image
              src="/plates/veg-thali-coastal.webp"
              alt=""
              width={420}
              height={420}
              unoptimized
              className="-mr-16 -mb-24 ml-auto w-52 transition-transform duration-700 group-hover:-rotate-12"
            />
          </Tile>
        </Reveal>
        <Reveal delay={0.08}>
          <Tile title="Change your mind freely" text="Tell Genie what to change and your cart follows.">
            <ul className="mt-auto flex flex-col items-end gap-2">
              {CHANGES.map((change) => (
                <li key={change} className="w-fit rounded-2xl rounded-br-md bg-warm-soft px-4 py-2 ring-1 ring-warm/35">
                  {change}
                </li>
              ))}
            </ul>
          </Tile>
        </Reveal>
        <Reveal className="md:col-span-2 lg:col-span-3">
          <article className="glass flex flex-col gap-6 rounded-3xl p-6 sm:p-10 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h3 className="font-display text-2xl leading-tight font-semibold sm:text-3xl">Nothing is ordered without your yes</h3>
              <p className="mt-3 max-w-xl text-lg text-muted">Genie always asks first. For orders above ₹2,000 it asks twice.</p>
            </div>
            <ul aria-label="Ways to say yes" className="flex flex-wrap gap-2 lg:shrink-0">
              {["yes", "haan", "place it", "go ahead"].map((word) => (
                <li key={word} className="rounded-full bg-warm px-5 py-2 text-lg font-bold text-on-warm">
                  {word}
                </li>
              ))}
            </ul>
          </article>
        </Reveal>
      </div>
    </section>
  );
}

/** One glass tile: a title, one or two sentences and something to look at. It lifts a little under the mouse. */
function Tile({ title, text, children }: { title: string; text: string; children: React.ReactNode }) {
  return (
    <article className="group glass flex h-full flex-col gap-6 overflow-hidden rounded-3xl p-6 transition-transform duration-300 hover:-translate-y-1">
      <div>
        <h3 className="text-xl font-semibold sm:text-2xl">{title}</h3>
        <p className="mt-2 max-w-md text-muted">{text}</p>
      </div>
      {children}
    </article>
  );
}
