"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { ApiError, callApi, forgetToken, getErrorMessage, readToken, saveToken } from "./api";
import type { Me } from "./types";

type SessionState =
  | { status: "loading" }
  | { status: "logged-out" }
  | { status: "problem"; message: string }
  | { status: "logged-in"; me: Me };

type Session = {
  session: SessionState;
  /** Load the user again, for example after they saved new preferences. */
  refresh: () => Promise<void>;
  logIn: (token: string) => Promise<void>;
  logOut: () => void;
};

const SessionContext = createContext<Session | null>(null);

/** Find out who the saved token belongs to. */
async function loadSession(): Promise<SessionState> {
  if (!readToken()) return { status: "logged-out" };
  try {
    return { status: "logged-in", me: await callApi<Me>("/api/me") };
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      forgetToken();
      return { status: "logged-out" };
    }
    return { status: "problem", message: getErrorMessage(error) };
  }
}

/** Remembers who is logged in, for every screen. */
export function SessionProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<SessionState>({ status: "loading" });

  const refresh = useCallback(async () => setSession(await loadSession()), []);

  useEffect(() => {
    loadSession().then(setSession);
  }, []);

  const logIn = useCallback(
    async (token: string) => {
      saveToken(token);
      await refresh();
    },
    [refresh],
  );

  const logOut = useCallback(() => {
    forgetToken();
    setSession({ status: "logged-out" });
  }, []);

  const value = useMemo(() => ({ session, refresh, logIn, logOut }), [session, refresh, logIn, logOut]);
  return <SessionContext value={value}>{children}</SessionContext>;
}

export function useSession(): Session {
  const value = useContext(SessionContext);
  if (!value) throw new Error("useSession needs a SessionProvider above it.");
  return value;
}
