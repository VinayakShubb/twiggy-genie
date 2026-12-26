import Image from "next/image";

/** Line icons. They are decoration, so screen readers skip them. */

const SHAPES = {
  pin: "M12 21s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11zM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
  clock: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2",
  shield: "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM9 12l2 2 4-4",
  send: "M12 19V5M6 11l6-6 6 6",
  back: "M15 5l-7 7 7 7",
  arrow: "M20 12H4.5M11 5.5L4.5 12l6.5 6.5",
  mic: "M12 15a3.5 3.5 0 0 0 3.5-3.5v-5a3.5 3.5 0 1 0-7 0v5A3.5 3.5 0 0 0 12 15zM5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3",
  stop: "M7 7h10v10H7z",
  close: "M6 6l12 12M18 6L6 18",
  menu: "M4 7h16M4 12h16M4 17h16",
  check: "M5 12.5l4.5 4.5L19 7.5",
  down: "M6 9l6 6 6-6",
  mail: "M4 6h16v12H4zM4 7l8 6 8-6",
};

type Props = { name: keyof typeof SHAPES; size?: number; strokeWidth?: number };

export function Icon({ name, size = 22, strokeWidth = 2 }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="shrink-0"
    >
      <path d={SHAPES[name]} />
    </svg>
  );
}

/** The food icons for the main screens, made for Twiggy. They are cut from one picture and saved in public/icons. */
export function FoodIcon({ name, size }: { name: "home" | "restaurants" | "orders" | "cart" | "profile"; size: number }) {
  return <Image src={`/icons/${name}.webp`} alt="" width={size} height={size} unoptimized className="shrink-0" />;
}
