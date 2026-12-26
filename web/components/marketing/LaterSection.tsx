import { Suspense } from "react";

/**
 * A section further down the page. The browser leaves it out of its work until the visitor comes near (see `.later` in
 * globals.css), and Suspense lets React wake up one section at a time instead of the whole page in one go.
 * Both keep the first moments smooth on slower phones.
 */
export function LaterSection({ children }: { children: React.ReactNode }) {
  return (
    <div className="later">
      <Suspense>{children}</Suspense>
    </div>
  );
}
