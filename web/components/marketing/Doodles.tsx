/** Lines drawn with a marker pen. `pathLength` makes every line 1 long, so all of them can be drawn the same way. */

type Props = { className?: string };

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
        vectorEffect="non-scaling-stroke"
        className="drawn-line"
      />
    </svg>
  );
}
