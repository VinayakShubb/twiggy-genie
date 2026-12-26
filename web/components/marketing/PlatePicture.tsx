import Image from "next/image";

/** Dishes photographed from straight above and cut out along the edge of the plate. */
export type PlateName =
  | "kadai-paneer"
  | "mysore-masala-dosa"
  | "paneer-butter-masala"
  | "paneer-tikka-salad"
  | "pani-puri"
  | "prawn-curry"
  | "veg-manchurian"
  | "veg-thali-coastal";

type Props = { name: PlateName; className?: string; /** Load at once instead of when it comes near. */ isUrgent?: boolean };

/** A round plate of food. It is decoration, so screen readers skip it. */
export function PlatePicture({ name, className = "", isUrgent = false }: Props) {
  return (
    <Image
      src={`/plates/${name}.webp`}
      alt=""
      width={420}
      height={420}
      unoptimized
      loading={isUrgent ? "eager" : "lazy"}
      className={`rounded-full shadow-[0_22px_40px_rgb(0_0_0/0.5)] ${className}`}
    />
  );
}
