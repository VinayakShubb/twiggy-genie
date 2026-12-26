"use client";

import { useEffect, useState } from "react";

let hasOpenedAPage = false;

/**
 * Next.js builds this again for every public page, so each new page rises softly into place.
 * The very first page skips it, because waiting for an animation would make the site feel slow to load.
 */
export default function PageTransition({ children }: { children: React.ReactNode }) {
  const [isFirstPage] = useState(!hasOpenedAPage);
  useEffect(() => {
    hasOpenedAPage = true;
  }, []);
  return <div className={`flex flex-1 flex-col ${isFirstPage ? "" : "animate-[rise_.45s_both]"}`}>{children}</div>;
}
