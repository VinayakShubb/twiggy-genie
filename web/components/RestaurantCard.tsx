import Link from "next/link";
import { getDishPicture } from "@/lib/food";
import { formatPrice } from "@/lib/format";
import { getRestaurantPhoto } from "@/lib/restaurantPhotos";
import type { RestaurantResult } from "@/lib/types";
import { RatingBadge } from "./Badges";
import { FoodPicture } from "./FoodPicture";
import { Icon } from "./Icons";

/** One restaurant, shown with its best dish that suits the user. */
export function RestaurantCard({ restaurant }: { restaurant: RestaurantResult }) {
  const bestDish = restaurant.matching_dishes[0];
  return (
    <Link href={`/restaurants/${restaurant.id}`} className="group block">
      <div className="mb-3 overflow-hidden rounded-2xl">
        <FoodPicture
          src={getRestaurantPhoto(restaurant.id)}
          className="aspect-4/3 w-full transition-transform duration-500 group-hover:scale-106"
        />
      </div>
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-lg font-semibold">{restaurant.name}</h3>
        <RatingBadge rating={restaurant.rating} />
      </div>
      <p className="text-muted">
        {restaurant.cuisine}
        {restaurant.distance_km !== null && ` · ${restaurant.distance_km} km`}
      </p>
      <p className="flex items-center gap-2 py-1.5">
        <FoodPicture src={getDishPicture(bestDish.name)} className="size-9 shrink-0 rounded-full" />
        <span className="truncate">
          {bestDish.name} · {formatPrice(bestDish.price)}
        </span>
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
