import type { Metadata, Viewport } from "next";
import { Hanken_Grotesk, Unbounded } from "next/font/google";
import { MoodProvider } from "@/lib/mood";
import { SessionProvider } from "@/lib/session";
import { SITE_URL } from "@/lib/site";
import "./globals.css";

/** Wide and round like Genie, for headings only. */
const unbounded = Unbounded({ subsets: ["latin", "latin-ext"], variable: "--font-unbounded" });
/** Easy to read at small sizes, for everything else. */
const hanken = Hanken_Grotesk({ subsets: ["latin", "latin-ext"], variable: "--font-hanken" });

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  // Public pages add their own title in front, such as "About us | Twiggy".
  title: { default: "Twiggy", template: "%s | Twiggy" },
  description: "Tell Genie what you feel like eating. It finds dishes that fit your budget, diet and allergies.",
  icons: { icon: "/logo.png" },
};

/** When the phone's keyboard opens, the page gets shorter, so the message box stays above it. */
export const viewport: Viewport = { interactiveWidget: "resizes-content" };

/** The outer page. Every screen can read who is logged in. */
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // The attribute lets Next.js jump to the top of a new page at once, although links inside a page scroll smoothly.
    <html lang="en" data-scroll-behavior="smooth" className={`${unbounded.variable} ${hanken.variable}`}>
      <body>
        <MoodProvider>
          <SessionProvider>{children}</SessionProvider>
        </MoodProvider>
      </body>
    </html>
  );
}
