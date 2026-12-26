/** Checks what people type into the public forms before anything is sent. */

import { useState } from "react";

/** Looks at one answer. Gives back what is wrong with it, or an empty text when it is fine. */
type Check = (answer: string) => string;

export const checkName: Check = (answer) => (answer.trim() ? "" : "Enter your name.");

export const checkEmail: Check = (answer) => {
  if (!answer.trim()) return "Enter your email address.";
  return /^\S+@\S+\.\S+$/.test(answer.trim()) ? "" : "This needs to look like name@example.com.";
};

export const checkPassword: Check = (answer) => (answer ? "" : "Enter your password.");

export const checkNewPassword: Check = (answer) => (answer.length >= 8 ? "" : "Use at least 8 characters.");

export const checkTopic: Check = (answer) => (answer ? "" : "Choose a topic.");

export const checkMessage: Check = (answer) => (answer.trim().length >= 10 ? "" : "Tell us a little more, at least 10 letters.");

/**
 * Remembers what is wrong with each field of a form. `checks` has one check for every field name.
 * Give the form `onBlur` and `onChange` from here, and call `findProblems` before sending.
 */
export function useFormChecks(checks: Record<string, Check>) {
  const [problems, setProblems] = useState<Record<string, string>>({});

  function checkField(field: EventTarget) {
    if (!("name" in field && "value" in field)) return;
    const name = String(field.name);
    const value = String(field.value);
    if (checks[name]) setProblems((others) => ({ ...others, [name]: checks[name](value) }));
  }

  return {
    problems,
    /** Leaving a field checks it. An empty one is left alone, because the visitor may still come back to it. */
    onBlur: (event: React.FocusEvent<HTMLFormElement>) => {
      if ((event.target as unknown as HTMLInputElement).value) checkField(event.target);
    },
    /** While someone corrects a mistake, the message goes away as soon as the answer is right. */
    onChange: (event: React.FormEvent<HTMLFormElement>) => {
      if (problems[(event.target as HTMLInputElement).name]) checkField(event.target);
    },
    /** Checks everything and puts the cursor into the first field with a problem. */
    findProblems: (form: HTMLFormElement): boolean => {
      const answers = new FormData(form);
      const found = Object.fromEntries(Object.entries(checks).map(([name, check]) => [name, check(String(answers.get(name) ?? ""))]));
      setProblems(found);
      const firstBadField = Object.keys(checks).find((name) => found[name]);
      if (firstBadField) (form.elements.namedItem(firstBadField) as HTMLElement).focus();
      return Boolean(firstBadField);
    },
  };
}
