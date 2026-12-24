import { flushSync } from "react-dom";

/**
 * Change the screen and let the browser animate from the old look to the new one. Parts with the same
 * view-transition-name glide to their new place. Older browsers simply switch.
 */
export function changeWithMotion(change: () => void) {
  const wantsLessMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!document.startViewTransition || wantsLessMotion) {
    change();
    return;
  }
  // The browser photographs the screen before and after this function, so React has to finish inside it.
  const animation = document.startViewTransition(() => flushSync(change));
  // A second change skips the first animation. The screen is still right, so there is nothing to report.
  animation.ready.catch(() => {});
}
