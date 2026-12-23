import Image from "next/image";

/** The Twiggy name in clay letters. Phones have less room, so they only show the t. */
export function Brand() {
  return (
    <>
      <Image src="/logo-t.webp" alt="Twiggy" width={233} height={360} unoptimized loading="eager" className="h-8 w-auto self-start md:hidden" />
      <Image src="/twiggy.webp" alt="Twiggy" width={660} height={239} unoptimized loading="eager" className="hidden h-9 w-auto self-start md:block" />
    </>
  );
}
