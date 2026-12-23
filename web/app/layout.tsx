import type { Metadata } from "next";
import { Figtree } from "next/font/google";
import { SessionProvider } from "@/lib/session";
import "./globals.css";

const figtree = Figtree({ subsets: ["latin", "latin-ext"], variable: "--font-figtree" });

export const metadata: Metadata = {
  title: "Twiggy Genie",
  description: "Tell Genie what you feel like eating. It finds dishes that fit your budget, diet and allergies.",
  icons: { icon: "/icon.svg" },
};

/** The outer page. Every screen can read who is logged in. */
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={figtree.variable}>
      <body>
        <SessionProvider>{children}</SessionProvider>
      </body>
    </html>
  );
}
