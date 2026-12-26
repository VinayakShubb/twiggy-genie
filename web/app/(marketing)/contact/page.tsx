import Link from "next/link";
import { ContactForm } from "@/components/marketing/ContactForm";
import { LiveGenie } from "@/components/marketing/LiveGenie";
import { MOODS } from "@/lib/moods";
import { buildMetadata, SUPPORT_EMAIL, SUPPORT_HOURS } from "@/lib/site";

export const metadata = buildMetadata("Contact us", "Ask a question, report a problem or share an idea with the people behind Twiggy.", "/contact");

export default function ContactPage() {
  return (
    <div className="site-width grid flex-1 content-start gap-x-24 gap-y-12 pt-12 pb-24 lg:grid-cols-[1fr_1.35fr] lg:pt-20 lg:pb-32">
      <h1 className="page-title lg:col-span-2">Talk to a human.</h1>
      <div className="flex flex-col gap-8">
        <p className="text-lg text-pretty text-ink/85">Genie does dinner. Everything else lands here.</p>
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
      <div>
        <ContactForm />
      </div>
    </div>
  );
}
