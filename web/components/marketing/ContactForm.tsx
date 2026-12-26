"use client";

import { useEffect, useRef, useState } from "react";
import { Icon } from "@/components/Icons";
import { checkEmail, checkMessage, checkName, checkTopic, useFormChecks } from "@/lib/formChecks";
import { SUPPORT_EMAIL } from "@/lib/site";
import { FormField } from "./FormField";

const TOPICS = ["A question", "Something went wrong", "An idea", "My data", "Something else"];
const CHECKS = { name: checkName, email: checkEmail, topic: checkTopic, message: checkMessage };
/** Some email apps cut off longer texts when a website opens them. */
const LONGEST_MESSAGE = 1000;

type Email = { subject: string; body: string };

/**
 * Twiggy can't send mail by itself. This form writes the email and opens it in the visitor's own email app,
 * and the text on the screen says so, because the message only leaves when they press send there.
 */
export function ContactForm() {
  const { problems, findProblems, onBlur, onChange } = useFormChecks(CHECKS);
  const [email, setEmail] = useState<Email | null>(null);
  const [isCopied, setIsCopied] = useState(false);
  const nextStep = useRef<HTMLDivElement>(null);

  // The form is much taller than the text that replaces it, so bring that text into view, also for screen readers.
  useEffect(() => {
    if (!email) return;
    nextStep.current!.focus({ preventScroll: true });
    nextStep.current!.scrollIntoView({ block: "center" });
  }, [email]);

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (findProblems(event.currentTarget)) return;
    const answers = new FormData(event.currentTarget);
    const newEmail = {
      subject: `Twiggy: ${answers.get("topic")}`,
      body: `${answers.get("message")}\n\n${answers.get("name")}\n${answers.get("email")}`,
    };
    setEmail(newEmail);
    setIsCopied(false);
    openEmailApp(newEmail);
  }

  function openEmailApp({ subject, body }: Email) {
    window.location.href = `mailto:${SUPPORT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  }

  async function copy({ subject, body }: Email) {
    await navigator.clipboard.writeText(`${subject}\n\n${body}`);
    setIsCopied(true);
  }

  return (
    <>
      {email && (
        <div ref={nextStep} tabIndex={-1} className="flex animate-[rise_.4s_both] flex-col items-start gap-5 outline-none">
          <span className="grid size-14 place-items-center rounded-full bg-warm text-on-warm">
            <Icon name="mail" size={28} />
          </span>
          <h2 className="font-display text-2xl leading-tight font-bold tracking-tight sm:text-3xl">Now press send in your email app</h2>
          <p className="leading-relaxed text-ink/85">Your message is written and waiting there. We get it once you send it.</p>
          <p className="leading-relaxed text-ink/85">
            Did nothing open? Copy the message and send it to <strong className="wrap-anywhere">{SUPPORT_EMAIL}</strong>.
          </p>
          <div className="flex flex-wrap gap-3">
            <button className="button-warm" onClick={() => copy(email)}>
              {isCopied ? "Copied" : "Copy the message"}
            </button>
            <button className="button-outline min-h-12! px-6!" onClick={() => setEmail(null)}>
              Change the message
            </button>
          </div>
        </div>
      )}
      {/* The form is only hidden, so the answers are still there when the visitor wants to change something. */}
      <form onSubmit={submit} onBlur={onBlur} onChange={onChange} noValidate hidden={email !== null}>
        <div className="grid gap-x-4 gap-y-2 sm:grid-cols-2">
          <FormField label="Name" problem={problems.name}>
            {(field) => <input {...field} name="name" required maxLength={100} autoComplete="name" />}
          </FormField>
          <FormField label="Email" problem={problems.email}>
            {(field) => <input {...field} name="email" type="email" required autoComplete="email" />}
          </FormField>
          <div className="sm:col-span-2">
            <FormField label="What is it about?" problem={problems.topic}>
              {(field) => (
                <select {...field} name="topic" required defaultValue="">
                  <option value="" disabled>
                    Choose a topic
                  </option>
                  {TOPICS.map((topic) => (
                    <option key={topic}>{topic}</option>
                  ))}
                </select>
              )}
            </FormField>
          </div>
          <div className="sm:col-span-2">
            <FormField label="Message" problem={problems.message} hint="Please leave out passwords.">
              {(field) => (
                <textarea {...field} name="message" required maxLength={LONGEST_MESSAGE} className={`${field.className} h-auto! min-h-36 py-3`} />
              )}
            </FormField>
          </div>
        </div>
        <button className="button-warm mt-3 w-full sm:w-auto">Write the email</button>
        <p className="mt-3 text-[15px] text-muted">This opens your own email app with the message ready to send.</p>
      </form>
    </>
  );
}
