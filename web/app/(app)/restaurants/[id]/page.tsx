"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { RatingBadge, VegMark } from "@/components/Badges";
import { CartSidebar } from "@/components/CartPanel";
import { FoodPicture } from "@/components/FoodPicture";
import { Icon } from "@/components/Icons";
import { QuantityButtons } from "@/components/QuantityButtons";
import { Loading, Problem } from "@/components/Status";
import { getDishPicture, getIngredients } from "@/lib/food";
import { formatPrice, getSpiceName } from "@/lib/format";
import { getRestaurantPhoto } from "@/lib/restaurantPhotos";
import type { Menu, MenuDish } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

/** One restaurant's menu. Dishes the user can't have come last, with the reason. */
export default function MenuPage() {
  const { id } = useParams<{ id: string }>();
  const { answer: menu, problem, reload } = useLoad<Menu>(`/api/restaurants/${id}/menu`);
  if (!menu) return problem ? <Problem message={problem} onRetry={reload} /> : <Loading text="Opening the menu" />;

  const { restaurant } = menu;
  const dishes = menu.dishes.toSorted(
    (first, second) => Number(second.allowed_for_you) - Number(first.allowed_for_you) || second.rating - first.rating,
  );
  return (
    <div className="page grid grid-cols-1 items-start gap-12 pt-5 lg:grid-cols-[minmax(0,1fr)_372px]">
      <section>
        <Link href="/restaurants" className="inline-flex min-h-11 items-center gap-1 font-semibold">
          <Icon name="back" />
          All restaurants
        </Link>
        <div className="flex flex-col gap-5 pt-3 pb-5">
          <FoodPicture src={getRestaurantPhoto(restaurant.id)} className="h-48 w-full rounded-3xl sm:h-72" />
          <div className="flex flex-col items-start gap-1.5">
            <h1 className="title">{restaurant.name}</h1>
            <p className="text-muted">
              {restaurant.cuisine} · Open {restaurant.open_hours}
            </p>
            <RatingBadge rating={restaurant.rating} />
          </div>
        </div>
        <p className="text-muted">{restaurant.description}</p>
        {!restaurant.is_open && (
          <p className="mt-4 rounded-xl bg-notice px-4 py-3 font-medium">This restaurant is closed right now.</p>
        )}
        <ul>
          {dishes.map((dish) => (
            <DishRow key={dish.id} dish={dish} canOrder={restaurant.is_open && dish.allowed_for_you} />
          ))}
        </ul>
      </section>
      <CartSidebar />
    </div>
  );
}

function DishRow({ dish, canOrder }: { dish: MenuDish; canOrder: boolean }) {
  return (
    <li className="flex justify-between gap-5 border-b border-line py-6">
      <div className="flex flex-col gap-1">
        <VegMark vegType={dish.veg_type} />
        <h2 className="text-lg font-semibold">{dish.name}</h2>
        <strong>{formatPrice(dish.price)}</strong>
        <p className="text-[15px] text-muted">
          Rated {dish.rating.toFixed(1)} · {getSpiceName(dish.spice_level)}
        </p>
        <p className="max-w-lg text-[15px] text-muted">Usually made with {getIngredients(dish.name)}.</p>
        {dish.blocked_reason && <p className="font-semibold text-alert">{dish.blocked_reason}</p>}
      </div>
      <div className="relative w-30 shrink-0 pb-5 sm:w-39">
        <FoodPicture
          src={getDishPicture(dish.name)}
          className={`h-25 w-full rounded-2xl sm:h-31 ${canOrder ? "" : "grayscale"}`}
        />
        {canOrder && (
          <div className="absolute bottom-0 left-1/2 -translate-x-1/2">
            <QuantityButtons dishId={dish.id} dishName={dish.name} raised />
          </div>
        )}
      </div>
    </li>
  );
}
