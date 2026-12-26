import Link from "next/link";
import { ContactForm } from "@/components/marketing/ContactForm";
import { LiveGenie } from "@/components/marketing/LiveGenie";
import { MOODS } from "@/lib/moods";
import { buildMetadata, SUPPORT_EMAIL, SUPPORT_HOURS } from "@/lib/site";

export const metadata = buildMetadata("Contact us", "Ask a question, report a problem or share an idea with the people behind Twiggy.", "/contact");

export default function ContactPage() {
  return (
    <div className="ambient ambient-flip site-width grid flex-1 content-start gap-10 py-10 lg:grid-cols-[1fr_1.15fr] lg:gap-16 lg:py-16">
      <div className="flex flex-col gap-8">
        <div className="flex flex-col gap-4">
          <h1 className="font-display text-4xl leading-[1.1] font-bold tracking-tight text-balance sm:text-5xl lg:text-6xl">Talk to a human</h1>
          <p className="max-w-md text-lg leading-relaxed text-pretty text-ink/85">Genie takes care of dinner. For everything else, write to us.</p>
        </div>
        <dl className="flex flex-col gap-5">
          <div>
            <dt className="text-muted">Email</dt>
            <dd>
              <a href={`mailto:${SUPPORT_EMAIL}`} className="text-lg font-semibold wrap-anywhere text-warm underline underline-offset-4">
                {SUPPORT_EMAIL}
              </a>
            </dd>
          </div>
          <div>
            <dt className="text-muted">We answer</dt>
            <dd className="text-lg font-semibold">{SUPPORT_HOURS}</dd>
          </div>
          <div>
            <dt className="text-muted">Maybe we already answered it</dt>
            <dd>
              <Link href="/#faq" className="text-lg font-semibold text-warm underline underline-offset-4">
                Read the common questions
              </Link>
            </dd>
          </div>
        </dl>
        <LiveGenie mood={MOODS[3]} feeling="listening" isUrgent className="hidden w-64 lg:block" />
      </div>
      <div className="glass glass-blur self-start rounded-[2.25rem] p-5 sm:p-8 lg:p-10">
        <ContactForm />
      </div>
    </div>
  );
}
