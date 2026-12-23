import Image from "next/image";

/** The logo and name. */
export function Brand({ hideNameOnPhone = false }: { hideNameOnPhone?: boolean }) {
  return (
    <span className="flex items-center gap-2.5 font-display text-lg font-semibold tracking-tight">
      <Image src="/icon.svg" alt="" width={34} height={34} unoptimized />
      <span className={hideNameOnPhone ? "sr-only md:not-sr-only" : ""}>Twiggy</span>
    </span>
  );
}
