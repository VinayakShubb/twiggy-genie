import { FoodPicture } from "@/components/FoodPicture";
import { CITIES, RESTAURANT_COUNT } from "@/lib/site";
import { Reveal } from "./Reveal";

/** A photo for each city, in the order of CITIES. */
const PHOTOS = ["south-indian-1", "south-indian-4", "north-indian-3", "biryani-2", "street-food-5", "north-indian-1"];

export function Cities() {
  return (
    <section id="cities" className="site-width flex flex-col gap-10 py-16 lg:py-24">
      <Reveal>
        <h2 className="site-title">Genie knows six cities</h2>
        <p className="mt-4 max-w-xl text-lg text-muted">
          {RESTAURANT_COUNT / CITIES.length} restaurants in each. In Chennai, Hyderabad and Mumbai some kitchens stay open till 2 am.
        </p>
      </Reveal>
      <ul className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-6">
        {CITIES.map((city, index) => (
          // On a laptop every second city hangs a little lower.
          <li key={city} className={index % 2 ? "lg:translate-y-8" : ""}>
            <Reveal delay={index * 0.06}>
              <div className="group relative overflow-hidden rounded-3xl">
                <FoodPicture
                  src={`/restaurants/${PHOTOS[index]}.webp`}
                  className="aspect-4/3 w-full transition-transform duration-700 group-hover:scale-106 lg:aspect-3/5"
                />
                <h3 className="glass glass-blur absolute inset-x-2 bottom-2 rounded-2xl py-2.5 text-center text-lg font-semibold">{city}</h3>
              </div>
            </Reveal>
          </li>
        ))}
      </ul>
    </section>
  );
}
