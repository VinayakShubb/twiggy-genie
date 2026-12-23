import Image from "next/image";

/** The Twiggy name. It is one picture, because every letter is made of the same clay as the t in the logo. */
export function Brand() {
  return <Image src="/twiggy.webp" alt="Twiggy" width={660} height={239} unoptimized loading="eager" className="h-10 w-auto self-start md:h-12" />;
}
