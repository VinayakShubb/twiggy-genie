import Image from "next/image";

/** A drawing of a dish. The name next to it already says what it is, so it needs no description. */
export function FoodPicture({ src, className }: { src: string; className: string }) {
  // The files are small drawings that stay sharp at any size, so Next.js has nothing to optimise.
  return <Image src={src} alt="" width={240} height={180} unoptimized className={`object-cover ${className}`} />;
}
