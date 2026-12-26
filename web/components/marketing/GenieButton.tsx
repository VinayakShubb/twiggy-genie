"use client";

import Link from "next/link";
import { useSession } from "@/lib/session";

/** The main button of the public site. It opens Genie for people who are logged in, and the log in page for others. */
export function GenieButton({ className = "" }: { className?: string }) {
  const { session } = useSession();
  const isLoggedIn = session.status === "logged-in";
  return (
    <Link href={isLoggedIn ? "/genie" : "/login"} className={`button-warm ${className}`}>
      {/* Both labels lie on top of each other, so the button keeps its size when we find out who is visiting. */}
      <span className="grid">
        <span aria-hidden={isLoggedIn} className={`col-start-1 row-start-1 ${isLoggedIn ? "invisible" : ""}`}>
          Talk to Genie
        </span>
        <span aria-hidden={!isLoggedIn} className={`col-start-1 row-start-1 ${isLoggedIn ? "" : "invisible"}`}>
          Continue to Genie
        </span>
      </span>
    </Link>
  );
}
