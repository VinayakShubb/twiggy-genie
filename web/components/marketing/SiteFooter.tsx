import Image from "next/image";
import Link from "next/link";
import { CITIES, SUPPORT_EMAIL, TAGLINE } from "@/lib/site";

const COLUMNS = [
  {
    title: "Product",
    links: [
      { href: "/#how-it-works", text: "How it works" },
      { href: "/#specialities", text: "What Genie can do" },
      { href: "/#cities", text: "Cities" },
    ],
  },
  {
    title: "Company",
    links: [
      { href: "/about", text: "About us" },
      { href: "/contact", text: "Contact us" },
    ],
  },
  {
    title: "Support",
    links: [
      { href: "/#faq", text: "FAQ" },
      { href: `mailto:${SUPPORT_EMAIL}`, text: "Email us" },
    ],
  },
  {
    title: "Legal",
    links: [
      { href: "/privacy", text: "Privacy" },
      { href: "/terms", text: "Terms" },
    ],
  },
];

/** PLACEHOLDERS: Twiggy has no accounts yet, so these are pictures and not links. */
const SOCIAL_ICONS = [
  { name: "Instagram", path: "M7.5 3h9A4.5 4.5 0 0 1 21 7.5v9a4.5 4.5 0 0 1-4.5 4.5h-9A4.5 4.5 0 0 1 3 16.5v-9A4.5 4.5 0 0 1 7.5 3zM12 15.8a3.8 3.8 0 1 0 0-7.6 3.8 3.8 0 0 0 0 7.6zM17.2 6.8h.01" },
  { name: "X", path: "M4 4l16 16M20 4L4 20" },
  { name: "YouTube", path: "M6 5.5h12a3.5 3.5 0 0 1 3.5 3.5v6a3.5 3.5 0 0 1-3.5 3.5H6A3.5 3.5 0 0 1 2.5 15V9A3.5 3.5 0 0 1 6 5.5zM10 9v6l5-3z" },
];

/** The bottom of every public page. */
export function SiteFooter() {
  return (
    <footer className="mt-auto border-t border-white/10 bg-black/25">
      <div className="site-width grid gap-10 py-14 md:grid-cols-[1.3fr_2fr] lg:py-16">
        <div className="flex flex-col items-start gap-4">
          <Image src="/twiggy.webp" alt="Twiggy" width={660} height={239} unoptimized className="h-10 w-auto" />
          <p className="max-w-xs text-muted">{TAGLINE}</p>
          <ul className="flex gap-2">
            {SOCIAL_ICONS.map(({ name, path }) => (
              <li key={name} title={`${name}, coming soon`} className="grid size-11 place-items-center rounded-xl border border-white/14 text-muted">
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" role="img" aria-label={`${name}, coming soon`}>
                  <path d={path} />
                </svg>
              </li>
            ))}
          </ul>
        </div>
        <nav aria-label="Footer" className="grid grid-cols-2 gap-8 sm:grid-cols-4">
          {COLUMNS.map(({ title, links }) => (
            <div key={title}>
              <h2 className="mb-2 font-semibold">{title}</h2>
              <ul>
                {links.map(({ href, text }) => (
                  <li key={href}>
                    <Link href={href} className="inline-flex min-h-10 items-center text-muted transition-colors hover:text-warm">
                      {text}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </nav>
      </div>
      <div className="site-width">
        <div className="flex flex-col gap-2 border-t border-white/10 py-6 text-[15px] text-muted md:flex-row md:justify-between">
          <p>© 2026 Twiggy Genie. All rights reserved.</p>
          <p>{CITIES.join(", ")}</p>
        </div>
      </div>
    </footer>
  );
}
