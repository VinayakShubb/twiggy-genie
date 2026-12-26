import { GenieButton } from "./GenieButton";
import { PlatePicture } from "./PlatePicture";
import { Reveal } from "./Reveal";

/** The last invitation before the footer. */
export function FinalCall({ title = "So, what do you feel like eating?" }: { title?: string }) {
  return (
    <section className="ambient site-width py-16 lg:py-24">
      <Reveal>
        <div className="glass relative overflow-hidden rounded-[2.25rem] px-6 py-24 text-center sm:py-32">
          <PlatePicture name="paneer-butter-masala" className="absolute -top-16 -left-14 w-44 sm:-top-14 sm:-left-10 sm:w-60 lg:w-72" />
          <PlatePicture name="veg-thali-coastal" className="absolute -right-14 -bottom-16 w-44 sm:-right-10 sm:-bottom-14 sm:w-60 lg:w-72" />
          <div className="relative flex flex-col items-center gap-7">
            <h2 className="site-title max-w-2xl">{title}</h2>
            <GenieButton />
          </div>
        </div>
      </Reveal>
    </section>
  );
}
