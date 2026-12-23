"use client";

import { PreferencesForm } from "@/components/PreferencesForm";
import { useSession } from "@/lib/session";

export default function PreferencesPage() {
  const { session, logOut } = useSession();
  if (session.status !== "logged-in") return null;

  const { user, profile } = session.me;
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-8 px-4 pt-7">
      <div>
        <h1 className="title">{profile ? "Food preferences" : `Welcome, ${user.name}`}</h1>
        {!profile && <p className="text-lg text-muted">Tell us what you eat, so we only suggest food that suits you.</p>}
      </div>
      <PreferencesForm profile={profile} />
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-6">
        <p className="text-muted">{user.email.endsWith("@twiggy.invalid") ? "You are using a demo account." : `Logged in as ${user.email}`}</p>
        <button className="button-outline" onClick={logOut}>
          Log out
        </button>
      </div>
    </div>
  );
}
