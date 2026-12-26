"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { callApi, getErrorMessage } from "@/lib/api";
import { useSession } from "@/lib/session";
import { Brand } from "./Brand";
import { FoodPicture } from "./FoodPicture";

const PICTURES = ["masala-dosa", "veg-hakka-noodles", "paneer-butter-masala", "rasmalai"];

/** The log in and sign up screens. They differ only in the name field and the words. */
export function AuthForm({ isNewAccount = false }: { isNewAccount?: boolean }) {
  const router = useRouter();
  const { session, logIn } = useSession();
  const [problem, setProblem] = useState("");
  const [isWorking, setIsWorking] = useState(false);

  // Runs after logging in, and also when someone who is already logged in opens this page.
  useEffect(() => {
    if (session.status === "logged-in") router.replace("/genie");
  }, [session, router]);

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const answers = Object.fromEntries(new FormData(event.currentTarget));
    openAccount(isNewAccount ? "/api/auth/signup" : "/api/auth/login", answers);
  }

  /** Sign up, log in and the demo all answer with a token, which logs the user in. */
  async function openAccount(path: string, answers?: object) {
    setIsWorking(true);
    setProblem("");
    try {
      const { token } = await callApi<{ token: string }>(path, "POST", answers);
      await logIn(token);
    } catch (error) {
      setProblem(getErrorMessage(error));
    }
    setIsWorking(false);
  }

  return (
    <main className="grid min-h-dvh lg:grid-cols-2">
      <div className="mx-auto flex w-full max-w-lg flex-col justify-center gap-6 px-6 py-10">
        <Brand />
        <div className="flex flex-col gap-3">
          <h1 className="font-display text-3xl leading-tight font-semibold tracking-tight text-balance sm:text-4xl">
            {isNewAccount ? "Create your account" : "Good food, picked for you."}
          </h1>
          <p className="text-lg text-muted">
            Tell Genie what you feel like. It finds dishes that fit your budget, diet and allergies.
          </p>
        </div>
        <form onSubmit={submit} className="flex flex-col gap-4">
          {isNewAccount && (
            <label className="flex flex-col gap-1.5 font-semibold">
              Name
              <input name="name" required maxLength={100} autoComplete="name" className="field" />
            </label>
          )}
          <label className="flex flex-col gap-1.5 font-semibold">
            Email
            <input name="email" type="email" required autoComplete="email" className="field" />
          </label>
          <label className="flex flex-col gap-1.5 font-semibold">
            Password
            <input
              name="password"
              type="password"
              required
              minLength={isNewAccount ? 8 : undefined}
              autoComplete={isNewAccount ? "new-password" : "current-password"}
              className="field"
            />
            {isNewAccount && <span className="text-[15px] font-normal text-muted">At least 8 characters</span>}
          </label>
          {problem && (
            <p role="alert" className="font-medium text-alert">
              {problem}
            </p>
          )}
          <button className="button" disabled={isWorking}>
            {isNewAccount ? "Create account" : "Log in"}
          </button>
        </form>
        {!isNewAccount && (
          <div className="flex flex-col gap-2">
            <button
              type="button"
              className="button-outline"
              disabled={isWorking}
              onClick={() => openAccount("/api/auth/demo")}
            >
              Try the demo account
            </button>
            <p className="text-[15px] text-muted">
              No sign-up needed. It is set to vegetarian with a peanut allergy in Bengaluru, and you can change that
              inside.
            </p>
          </div>
        )}
        <p>
          {isNewAccount ? "Already have an account? " : "New to Twiggy? "}
          <Link href={isNewAccount ? "/login" : "/signup"} className="font-semibold text-accent underline">
            {isNewAccount ? "Log in" : "Create an account"}
          </Link>
        </p>
      </div>
      <div className="hidden max-h-dvh grid-cols-2 grid-rows-2 gap-3 p-3 lg:sticky lg:top-0 lg:grid">
        {PICTURES.map((name) => (
          <FoodPicture key={name} src={`/dishes/${name}.webp`} className="size-full min-h-0 rounded-2xl" />
        ))}
      </div>
    </main>
  );
}
