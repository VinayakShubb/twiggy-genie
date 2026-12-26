import Link from "next/link";
import { Icon } from "@/components/Icons";
import { Reveal } from "./Reveal";

const QUESTIONS: { question: string; answer: React.ReactNode }[] = [
  {
    question: "Will real food arrive at my door?",
    answer:
      "Not yet. The restaurants, menus and orders on Twiggy are simulated, so you never pay and no food is delivered. Everything else works as it should: search, safety checks, your cart, ordering and tracking.",
  },
  {
    question: "Can Genie order something I didn’t agree to?",
    answer: "No. Genie shows you the dishes, the total and the address, and then waits for your yes. For orders above ₹2,000 it asks a second time.",
  },
  {
    question: "How does Genie handle allergies?",
    answer:
      "You choose your allergies once. Dishes that list one of them can’t be added to your cart, and Genie offers something safe instead. It relies on what restaurants list and can’t know what else is in a kitchen, so please ask the restaurant if your allergy is serious.",
  },
  {
    question: "Which languages can I use?",
    answer: "English, Hindi and Hinglish, typed or spoken. When you speak, Genie answers in the language you used.",
  },
  {
    question: "Can I cancel an order?",
    answer: "Yes, until the kitchen starts cooking. Tell Genie, or use the button on the order’s page.",
  },
  {
    question: "Can I order from two restaurants at once?",
    answer: "Each order comes from one restaurant. If a dish is only sold somewhere else, Genie can offer it as a second order.",
  },
  {
    question: "Do I need an account to try it?",
    answer: (
      <>
        No. Open the <Link href="/login" className="font-semibold text-warm underline">log in page</Link> and choose the demo account. It is ready at once and belongs only to you.
      </>
    ),
  },
];

/** Questions that open and close. The browser's own "details" does the work, so it needs no script. */
export function Faq() {
  return (
    <section id="faq" className="ambient ambient-flip site-width grid gap-10 py-16 lg:grid-cols-[1fr_1.7fr] lg:py-24">
      <Reveal>
        <h2 className="site-title">Good to know</h2>
      </Reveal>
      <Reveal className="flex flex-col gap-3">
        {QUESTIONS.map(({ question, answer }, index) => (
          // The shared name closes one question when another one opens.
          <details key={question} name="faq" open={index === 0} className="faq glass rounded-2xl">
            <summary className="flex min-h-16 cursor-pointer items-center justify-between gap-4 px-5 py-4 text-lg font-semibold sm:px-6">
              {question}
              <span className="faq-arrow">
                <Icon name="down" />
              </span>
            </summary>
            <p className="max-w-[65ch] px-5 pb-6 leading-relaxed text-ink/80 sm:px-6">{answer}</p>
          </details>
        ))}
      </Reveal>
    </section>
  );
}
