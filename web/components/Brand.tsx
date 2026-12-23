import Image from "next/image";

/** The name Twiggy. Its first letter is the logo: a clay t with a leaf. */
export function Brand() {
  return (
    <span className="block font-display text-xl leading-none font-semibold tracking-tight whitespace-nowrap md:text-2xl">
      {/* Screen readers get the whole word, because the t is a picture. */}
      <span className="sr-only">Twiggy</span>
      <span aria-hidden>
        <Image src="/logo-t.webp" alt="" width={233} height={360} unoptimized className="mr-px inline-block h-[1.5em] w-auto align-baseline" />
        wiggy
      </span>
    </span>
  );
}
