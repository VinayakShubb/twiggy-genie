"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { CartNotice } from "@/components/CartNotice";
import { Header } from "@/components/Header";
import { PageBackground } from "@/components/PageBackground";
import { PhoneTabs } from "@/components/PhoneTabs";
import { Loading, Problem } from "@/components/Status";
import { CartProvider } from "@/lib/cart";
import { ChatProvider } from "@/lib/chat";
import { useSession } from "@/lib/session";

/** Everything behind the login. The background stays in place while the user goes from screen to screen. */
export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <PageBackground />
      <SignedInOnly>{children}</SignedInOnly>
    </>
  );
}

/** New users fill in their food preferences first, because we can't know what is safe without them. */
function SignedInOnly({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { session, refresh } = useSession();
  const isLoggedIn = session.status === "logged-in";
  const needsPreferences = isLoggedIn && !session.me.profile && pathname !== "/preferences";

  useEffect(() => {
    if (session.status === "logged-out") router.replace("/login");
    if (needsPreferences) router.replace("/preferences");
  }, [session, needsPreferences, router]);

  if (session.status === "problem") return <Problem message={session.message} onRetry={refresh} />;
  if (!isLoggedIn || needsPreferences) return <Loading />;
  return (
    // The key gives a different user a fresh cart and chat.
    <CartProvider key={session.me.user.id} hasPreferences={session.me.profile !== null}>
      <ChatProvider>
        <div className="app-shell flex min-h-dvh flex-col">
          <Header profile={session.me.profile} />
          <main className="flex flex-1 flex-col pb-4 md:pb-10">{children}</main>
          <PhoneTabs />
        </div>
        <CartNotice />
      </ChatProvider>
    </CartProvider>
  );
}
