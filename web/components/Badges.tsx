/** The green rating label. */
export function RatingBadge({ rating }: { rating: number }) {
  return (
    <span className="inline-flex shrink-0 items-center gap-1 rounded-md bg-good px-1.5 py-0.5 text-sm font-bold text-white">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
        <path d="M12 2l3 7 7.5.6-5.7 5 1.7 7.4L12 18l-6.5 4 1.7-7.4-5.7-5L9 9z" />
      </svg>
      <span className="sr-only">Rated </span>
      {rating.toFixed(1)}
    </span>
  );
}

const DIET_LABELS: Record<string, string> = { veg: "Veg", egg: "Contains egg" };

/** The dot in a square that Indian menus use for veg and non-veg. */
export function VegMark({ vegType }: { vegType: string }) {
  const color = vegType === "veg" ? "text-good" : "text-brand-dark";
  return (
    <span className={`flex items-center gap-2 text-sm font-semibold ${color}`}>
      <span className="grid size-4 place-items-center rounded border-[1.5px] border-current">
        <span className="size-[7px] rounded-full bg-current" />
      </span>
      {DIET_LABELS[vegType] ?? "Non-veg"}
    </span>
  );
}
