import Image from "next/image";
import Link from "next/link";
import { Chapters } from "@/components/marketing/Chapters";
import { Underline } from "@/components/marketing/Doodles";
import { FinalCall } from "@/components/marketing/FinalCall";
import { SmoothScroll } from "@/components/marketing/SmoothScroll";
import { getStillPicture, MOODS } from "@/lib/moods";
import { buildMetadata } from "@/lib/site";

export const metadata = buildMetadata(
  "About us",
  "Twiggy is for people who would rather say what they feel like eating than scroll through menus. Read how Genie came to be.",
  "/about",
);

const CHANGES = [
  { before: "Thirty open tabs", after: "One sentence" },
  { before: "Reading every ingredient", after: "Ticking “peanuts” once" },
  { before: "Starting over", after: "“Something less spicy”" },
];

export default function AboutPage() {
  return (
    <>
      <section className="about-hero">
        <Image src="/large/veg-dum-biryani.webp" alt="A clay pot of vegetable biryani" width={774} height={765} unoptimized loading="eager" fetchPriority="high" className="about-photo" />
        <div className="site-width about-words">
          <h1 className="about-title">Half an hour of scrolling. Same biryani as last week.</h1>
          <p className="mt-4 lg:mt-6 lg:text-xl">There had to be a faster way to dinner.</p>
        </div>
      </section>

      <section className="site-width py-20 lg:py-52">
        <p className="about-friend">
          A friend who knows you just asks what you want. You say something spicy <Picture src="/dishes/kadai-paneer.webp" /> and not too expensive, and they remember that peanuts <Picture src="/dishes/bhel-puri.webp" /> are a no. Genie{" "}
          <Picture src={getStillPicture(MOODS[0])} isGenie /> is that friend.
        </p>
      </section>

      <Chapters />

      <section className="site-width py-20 lg:py-48">
        <h2 className="text-muted lg:text-xl">What you can stop doing</h2>
        <ul className="mt-6 flex flex-col gap-7 lg:mt-8 font-display font-semibold tracking-tight lg:gap-12">
          {CHANGES.map(({ before, after }, index) => (
            // Every pair starts a little further to the right than the one above it.
            <li key={before} className={["", "lg:ml-[8%]", "lg:ml-[16%]"][index]}>
              <s className="old-way text-lg no-underline lg:text-3xl">
                {before}
                <Underline />
              </s>
              <p className="mt-1 text-[1.75rem] leading-tight font-bold tracking-tighter lg:leading-none lg:text-6xl">{after}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="site-width pb-20 lg:pb-40">
        <h2 className="page-title">Made by Vinayak.</h2>
        <p className="mt-4 max-w-xl lg:mt-6 lg:ml-[34%] lg:text-xl">
          Got an idea, or did something break?{" "}
          <Link href="/contact" className="font-semibold text-warm underline underline-offset-4">
            Write to me
          </Link>
          .
        </p>
      </section>

      <FinalCall />
      <SmoothScroll />
    </>
  );
}

/** A small picture between two words. */
function Picture({ src, isGenie = false }: { src: string; isGenie?: boolean }) {
  return <Image src={src} alt="" width={640} height={isGenie ? 576 : 640} unoptimized loading="lazy" className={isGenie ? "rounded-none! object-contain!" : ""} />;
}
