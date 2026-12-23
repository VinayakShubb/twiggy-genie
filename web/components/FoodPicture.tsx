import Image from "next/image";

/** A picture of a dish or a restaurant. The name next to it already says what it is, so it needs no description. */
export function FoodPicture({ src, className }: { src: string; className: string }) {
  // The files are already small, so Next.js has nothing to optimise.
  return <Image src={src} alt="" width={240} height={180} unoptimized className={`object-cover ${className}`} />;
}
