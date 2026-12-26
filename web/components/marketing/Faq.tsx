import Link from "next/link";
import { Icon } from "@/components/Icons";

const QUESTIONS: { question: string; answer: React.ReactNode }[] = [
  {
    question: "Will real food show up?",
    answer: "Not yet. The restaurants, menus and orders are simulated, so you never pay and nobody rings your bell. Everything before that works.",
  },
  {
    question: "Can Genie order without asking me?",
    answer: "No. You see the dishes, the total and the address first, and nothing is placed until you say yes. Above ₹2,000 it asks twice.",
  },
  {
    question: "How far can I trust it with my allergy?",
    answer:
      "Dishes that list your allergen can’t get into your cart. But Genie only knows what restaurants list, not what else is in their kitchen. If your allergy is serious, call the restaurant.",
  },
  {
    question: "Hindi mein baat kar sakte hain?",
    answer: "Haan. Hindi, Hinglish or English, typed or spoken. It answers in whatever you used.",
  },
  {
    question: "Do I have to sign up?",
    answer: (
      <>
        No. Pick the demo account on the <Link href="/login" className="font-semibold text-warm underline underline-offset-4">log in page</Link> and you’re in.
      </>
    ),
  },
];

/** Questions that open and close. The browser's own "details" does the work, so it needs no script. */
export function Faq() {
  return (
    <section id="faq" className="site-width py-20 lg:py-40">
      <h2 lang="hi-Latn" className="font-display text-[11.5vw] leading-none font-bold tracking-[-0.04em] lg:text-[9.5vw]">
        Haan, but…
      </h2>
      <div className="mt-10 lg:mt-14 lg:ml-[34%]">
        {QUESTIONS.map(({ question, answer }, index) => (
          // The shared name closes one question when another one opens.
          <details key={question} name="faq" open={index === 0} className="faq border-b border-white/14 last:border-0">
            <summary className="flex min-h-15 cursor-pointer items-center justify-between gap-6 py-3.5 text-[1.075rem] max-lg:leading-snug lg:min-h-18 lg:py-4 font-semibold lg:text-2xl">
              {question}
              <span className="faq-arrow">
                <Icon name="down" />
              </span>
            </summary>
            <p className="max-w-[58ch] pb-6 leading-relaxed text-ink/80 lg:pb-7 lg:text-lg">{answer}</p>
          </details>
        ))}
      </div>
    </section>
  );
}
