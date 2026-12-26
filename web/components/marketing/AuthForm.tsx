"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { callApi, getErrorMessage } from "@/lib/api";
import { checkEmail, checkName, checkNewPassword, checkPassword, useFormChecks } from "@/lib/formChecks";
import { useSession } from "@/lib/session";
import { useGenieFeeling } from "./AccountFrame";
import { FormField } from "./FormField";

const LOG_IN_CHECKS = { email: checkEmail, password: checkPassword };
const SIGN_UP_CHECKS = { name: checkName, email: checkEmail, password: checkNewPassword };

/** The log in and sign up forms. They differ only in the name field and the words. */
export function AuthForm({ isNewAccount = false }: { isNewAccount?: boolean }) {
  const router = useRouter();
  const { session, logIn } = useSession();
  const { problems, findProblems, onBlur, onChange } = useFormChecks(isNewAccount ? SIGN_UP_CHECKS : LOG_IN_CHECKS);
  const showFeeling = useGenieFeeling();
  const [problem, setProblem] = useState("");
  /** Which button is busy, so that only that one says so. */
  const [working, setWorking] = useState<"form" | "demo" | null>(null);
  const [isPasswordVisible, setIsPasswordVisible] = useState(false);

  // Runs after logging in, and also when someone who is already logged in opens this page.
  useEffect(() => {
    if (session.status === "logged-in") router.replace("/genie");
  }, [session, router]);

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    if (findProblems(form)) {
      showFeeling("worried");
      return;
    }
    openAccount("form", isNewAccount ? "/api/auth/signup" : "/api/auth/login", Object.fromEntries(new FormData(form)));
  }

  /** Sign up, log in and the demo all answer with a token, which logs the user in. */
  async function openAccount(button: "form" | "demo", path: string, answers?: object) {
    setWorking(button);
    setProblem("");
    showFeeling("thinking");
    try {
      const { token } = await callApi<{ token: string }>(path, "POST", answers);
      showFeeling("overjoyed");
      await logIn(token);
    } catch (error) {
      setProblem(getErrorMessage(error));
      showFeeling("worried");
    }
    setWorking(null);
  }

  return (
    <div className="flex animate-[rise_.4s_both] flex-col gap-6">
      <h1 className="font-display text-4xl leading-none font-bold tracking-tighter sm:text-5xl">
        {isNewAccount ? "Naya face? Aao, baitho." : "Phir se bhook lagi?"}
      </h1>
      <form
        onSubmit={submit}
        onBlur={onBlur}
        onChange={onChange}
        onFocus={() => showFeeling("listening")}
        // Our own messages appear below the fields instead of the bubbles of the browser.
        noValidate
        className="flex flex-col gap-2"
      >
        {isNewAccount && (
          <FormField label="Name" problem={problems.name}>
            {(field) => <input {...field} name="name" required maxLength={100} autoComplete="name" />}
          </FormField>
        )}
        <FormField label="Email" problem={problems.email}>
          {(field) => <input {...field} name="email" type="email" required autoComplete="email" />}
        </FormField>
        <FormField label="Password" problem={problems.password} hint={isNewAccount ? "At least 8 characters" : undefined}>
          {(field) => (
            <div className="relative">
              <input
                {...field}
                name="password"
                type={isPasswordVisible ? "text" : "password"}
                required
                autoComplete={isNewAccount ? "new-password" : "current-password"}
                className={`${field.className} pr-20`}
              />
              <button
                type="button"
                aria-pressed={isPasswordVisible}
                aria-label="Show the password"
                onClick={() => setIsPasswordVisible(!isPasswordVisible)}
                className="absolute inset-y-1 right-1 rounded-lg px-4 font-semibold text-muted hover:text-ink"
              >
                {isPasswordVisible ? "Hide" : "Show"}
              </button>
            </div>
          )}
        </FormField>
        {problem && (
          <p role="alert" className="rounded-xl border border-alert/40 bg-alert/10 px-4 py-3 font-medium text-alert">
            {problem}
          </p>
        )}
        <button className="button-warm mt-1 disabled:opacity-70" disabled={working !== null}>
          {working === "form" ? "One moment..." : isNewAccount ? "Create account" : "Log in"}
        </button>
      </form>
      <div className="flex flex-col gap-4 border-t border-white/14 pt-6 sm:flex-row sm:items-center">
        <div className="flex-1">
          <h2 className="font-semibold">Just looking?</h2>
          <p className="text-[15px] text-muted">The demo is vegetarian, avoids peanuts and needs no sign-up.</p>
        </div>
        <button
          type="button"
          className="button-outline min-h-12! shrink-0 px-5! disabled:opacity-70"
          disabled={working !== null}
          onClick={() => openAccount("demo", "/api/auth/demo")}
        >
          {working === "demo" ? "One moment..." : "Try a demo account"}
        </button>
      </div>
    </div>
  );
}
