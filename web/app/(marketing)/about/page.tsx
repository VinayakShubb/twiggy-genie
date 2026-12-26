import Image from "next/image";
import Link from "next/link";
import { FinalCall } from "@/components/marketing/FinalCall";
import { LiveGenie } from "@/components/marketing/LiveGenie";
import { PlatePicture } from "@/components/marketing/PlatePicture";
import { Reveal } from "@/components/marketing/Reveal";
import { Timeline } from "@/components/marketing/Timeline";
import { Icon } from "@/components/Icons";
import { MOODS } from "@/lib/moods";
import { buildMetadata } from "@/lib/site";

export const metadata = buildMetadata(
  "About us",
  "Twiggy makes ordering food feel like texting a friend who knows your taste. Read what we care about and how Genie came to be.",
  "/about",
);

const VALUES = [
  {
    title: "Care for what you can’t eat",
    text: "Your diet and allergies are checked every time a dish goes into your cart, and once more before you order.",
    picture: "/dishes/idli-sambar.webp",
  },
  {
    title: "Honest prices",
    text: "The total you see is the total of your order. Nothing is added at the last step.",
    picture: "/dishes/pav-bhaji.webp",
  },
  {
    title: "Your yes, always",
    text: "Genie can suggest, search and fill your cart. Only you can decide to order.",
    picture: "/dishes/masala-dosa.webp",
  },
];

const COMPARISON = [
  { before: "Scroll through a long list of restaurants", after: "Say one sentence" },
  { before: "Open every dish to check what is in it", after: "Tell Genie your allergies once" },
  { before: "Start again when you change your mind", after: "Say “something less spicy”" },
  { before: "Find out the total at the end", after: "See the total before you say yes" },
];

export default function AboutPage() {
  return (
    <>
      <section className="site-width grid items-center gap-6 pt-10 pb-16 lg:grid-cols-[1.2fr_1fr] lg:pt-16 lg:pb-24">
        <div className="flex flex-col gap-6">
          <h1 className="font-display text-4xl leading-[1.1] font-bold tracking-tight text-balance sm:text-5xl lg:text-6xl">
            Like texting a friend who <span className="text-warm">knows your taste</span>
          </h1>
          <p className="max-w-xl text-lg leading-relaxed text-ink/85">
            That is what ordering food should feel like. It is why we make Twiggy.
          </p>
        </div>
        <div className="relative mx-auto w-full max-w-md">
          <PlatePicture name="mysore-masala-dosa" isUrgent className="floating absolute -top-4 -left-2 w-32 sm:w-40" />
          <PlatePicture name="veg-manchurian" isUrgent className="floating absolute -right-2 bottom-0 w-28 [animation-duration:7s] sm:w-36" />
          <div className="relative px-10 pt-10">
            <LiveGenie mood={MOODS[5]} feeling="excited" isUrgent />
          </div>
        </div>
      </section>

      <section className="ambient site-width py-16 lg:py-24">
        <Reveal>
          <div className="glass grid gap-8 overflow-hidden rounded-[2.25rem] lg:grid-cols-[1fr_1.2fr]">
            <Image src="/dishes/veg-dum-biryani.webp" alt="A clay pot of vegetable biryani" width={640} height={640} unoptimized className="h-64 w-full object-cover lg:h-full" />
            <div className="flex flex-col justify-center gap-5 px-6 pb-8 sm:px-10 lg:py-14 lg:pr-14 lg:pl-4">
              <h2 className="site-title">Why Genie exists</h2>
              <p className="text-lg leading-relaxed text-ink/85">
                You are hungry, so you open an app. Then come the lists, the filters and the menus, and half an hour later you order the same thing as last week.
              </p>
              <p className="text-lg leading-relaxed text-ink/85">
                A friend who knows you does it better. You say “something spicy, not too expensive”, and they already remember that you don’t eat peanuts. Genie is made to be that friend.
              </p>
            </div>
          </div>
        </Reveal>
      </section>

      <section className="site-width grid gap-10 py-16 lg:grid-cols-[1fr_1.6fr] lg:py-24">
        <Reveal className="lg:sticky lg:top-28 lg:self-start">
          <h2 className="site-title">What we care about</h2>
        </Reveal>
        <ul className="flex flex-col gap-4">
          {VALUES.map(({ title, text, picture }, index) => (
            <li key={title}>
              <Reveal delay={index * 0.06}>
                <article className="glass flex items-center gap-5 rounded-3xl p-4 transition-transform duration-300 hover:-translate-y-1 sm:gap-7 sm:p-5">
                  <Image src={picture} alt="" width={640} height={640} unoptimized className="size-24 shrink-0 rounded-2xl object-cover sm:size-36" />
                  <div>
                    <h3 className="text-xl font-semibold sm:text-2xl">{title}</h3>
                    <p className="mt-2 leading-relaxed text-ink/80">{text}</p>
                  </div>
                </article>
              </Reveal>
            </li>
          ))}
        </ul>
      </section>

      <section className="ambient site-width flex flex-col gap-10 py-16 lg:py-24">
        <Reveal className="text-center">
          <h2 className="site-title">What makes Genie different</h2>
        </Reveal>
        <Reveal className="mx-auto w-full max-w-4xl">
          <table className="glass w-full border-separate border-spacing-0 overflow-hidden rounded-[2rem] text-left">
            <thead>
              <tr className="font-display text-base sm:text-xl">
                <th scope="col" className="w-1/2 p-5 font-medium text-muted sm:p-8 sm:pb-5">
                  The usual way
                </th>
                <th scope="col" className="bg-warm/12 p-5 font-semibold text-warm sm:p-8 sm:pb-5">
                  With Genie
                </th>
              </tr>
            </thead>
            <tbody className="align-top sm:text-lg">
              {COMPARISON.map(({ before, after }) => (
                <tr key={before} className="[&:last-child>td]:pb-7 sm:[&:last-child>td]:pb-9">
                  <td className="px-5 py-3 text-muted sm:px-8">{before}</td>
                  <td className="bg-warm/12 px-5 py-3 font-semibold sm:px-8">
                    <span className="flex gap-3">
                      <span className="mt-0.5 text-warm">
                        <Icon name="check" size={20} />
                      </span>
                      {after}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Reveal>
      </section>

      <Timeline />

      <section className="site-width py-16 lg:py-20">
        <Reveal className="mx-auto flex max-w-3xl flex-col items-center gap-5 text-center">
          <h2 className="site-title">Built by Vinayak</h2>
          <p className="text-lg leading-relaxed text-ink/85">
            Twiggy is designed and built by Vinayak. If you have an idea, or something didn’t work the way it should, your message is welcome.
          </p>
          <Link href="/contact" className="button-glass">
            Write to us
          </Link>
        </Reveal>
      </section>

      <FinalCall title="Hungry already?" />
    </>
  );
}
