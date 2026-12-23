/** Line icons. They are decoration, so screen readers skip them. */

const SHAPES = {
  // Genie's head with its twig.
  home: "M12 21a7.5 7 0 1 0 0-14 7.5 7 0 0 0 0 14zM12 7c0-2 .8-3.5 3.5-4M9.5 12.5v2M14.5 12.5v2",
  // A handi with its lid.
  restaurants: "M4 11h16c0 5-2.5 9-5 9H9c-2.5 0-5-4-5-9zM6 8c1-2 3.3-3 6-3s5 1 6 3M12 5V3M2.5 11h19",
  // A three-tier tiffin.
  orders: "M6 8h12v4H6zM6 12h12v4H6zM6 16h12v4.5H6zM8 8V6a4 3 0 0 1 8 0v2",
  // A takeaway bag with a leaf.
  cart: "M5 8h14l-1 13H6zM9 8a3 3 0 0 1 6 0M10 16c0-2.5 1.5-3.5 4.5-3.5 0 3-1.5 4.5-4.5 3.5z",
  // A chef's hat.
  person: "M7 20h10v-6.5a4 4 0 0 0 .5-7.5 5.8 5.8 0 0 0-11 0 4 4 0 0 0 .5 7.5zM7 16.5h10",
  pin: "M12 21s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11zM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
  clock: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2",
  shield: "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM9 12l2 2 4-4",
  send: "M12 19V5M6 11l6-6 6 6",
  back: "M15 5l-7 7 7 7",
  close: "M6 6l12 12M18 6L6 18",
};

export function Icon({ name, size = 22 }: { name: keyof typeof SHAPES; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="shrink-0"
    >
      <path d={SHAPES[name]} />
    </svg>
  );
}
