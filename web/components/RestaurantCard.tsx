import Link from "next/link";
import { getDishPicture } from "@/lib/food";
import { formatPrice } from "@/lib/format";
import type { RestaurantResult } from "@/lib/types";
import { RatingBadge } from "./Badges";
import { FoodPicture } from "./FoodPicture";
import { Icon } from "./Icons";

/** One restaurant on the home screen, shown with its best dish that suits the user. */
export function RestaurantCard({ restaurant }: { restaurant: RestaurantResult }) {
  const bestDish = restaurant.matching_dishes[0];
  return (
    <Link href={`/restaurants/${restaurant.id}`} className="group block">
      <FoodPicture
        src={getDishPicture(bestDish.name)}
        className="mb-3 aspect-video w-full rounded-2xl transition-transform group-hover:scale-[0.98] sm:aspect-4/3"
      />
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-lg font-semibold">{restaurant.name}</h3>
        <RatingBadge rating={restaurant.rating} />
      </div>
      <p className="text-muted">
        {restaurant.cuisine}
        {restaurant.distance_km !== null && ` · ${restaurant.distance_km} km`}
      </p>
      <p className="truncate">
        {bestDish.name} · {formatPrice(bestDish.price)}
      </p>
      {restaurant.eta_minutes !== null && (
        <p className="flex items-center gap-1.5 font-medium">
          <Icon name="clock" size={18} />
          From {restaurant.eta_minutes} min
        </p>
      )}
    </Link>
  );
}
