/**
 * Lines drawn with a marker pen. `pathLength` makes every line 1 long, so all of them can be drawn the same way:
 * the dash is as long as the line, and pushing it back by 1.1 hides it, round ends included.
 */

type Props = { className?: string };

/** Two angry strokes through something that is not allowed. */
export function Scribble({ className = "" }: Props) {
  return (
    <svg viewBox="0 0 300 300" preserveAspectRatio="none" fill="none" aria-hidden="true" className={className}>
      {["M22 40C92 104 190 190 282 268", "M276 24C214 96 116 184 18 280"].map((path) => (
        <path key={path} d={path} pathLength={1} strokeDasharray="1 3" stroke="currentColor" strokeWidth="16" strokeLinecap="round" />
      ))}
    </svg>
  );
}

/** A quick line under a word. It draws itself when the page opens. */
export function Underline({ className = "" }: Props) {
  return (
    <svg viewBox="0 0 400 40" preserveAspectRatio="none" fill="none" aria-hidden="true" className={className}>
      <path
        d="M6 25C70 12 150 9 238 13c54 2 104 6 152 5-60 2-150 5-236 15"
        pathLength={1}
        stroke="currentColor"
        strokeWidth="7"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="drawn-line"
      />
    </svg>
  );
}

/**
 * The headline font draws "j" as a straight bar, which looks unfinished in huge letters. So the real letter stays as text,
 * but invisible, and the same letter with a curl is drawn over it. The numbers are font units: 1000 is the text size.
 */
export function CurledJ() {
  return (
    <span className="relative text-transparent">
      j
      <svg viewBox="0 -995 317 1240" fill="currentColor" aria-hidden="true" className="absolute top-0 left-0 h-[1.24em] w-[0.317em] overflow-visible text-ink">
        <path d="M56-580 159-560 261-580V10Q261 95 211 142 161 190 70 190-10 190-95 165V50Q-25 74 5 74 56 74 56 20Z" />
        <ellipse cx="159" cy="-726" rx="119" ry="99" />
      </svg>
    </span>
  );
}
