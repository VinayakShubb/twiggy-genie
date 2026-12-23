import { getDishPicture } from "@/lib/food";
import { formatPrice } from "@/lib/format";
import type { DishSummary } from "@/lib/types";
import { FoodPicture } from "./FoodPicture";

/** A suggested dish. The button on the right is passed in, because the chat and the home screen need different ones. */
export function DishCard({ dish, children }: { dish: DishSummary; children: React.ReactNode }) {
  return (
    <div className="flex w-full max-w-xl items-center gap-3 rounded-2xl border border-line bg-white p-2.5 sm:gap-4">
      <FoodPicture src={getDishPicture(dish.name)} className="h-[72px] w-[76px] shrink-0 rounded-xl sm:h-[84px] sm:w-[104px]" />
      <div className="min-w-0 flex-1">
        <div className="font-semibold">{dish.name}</div>
        <div className="text-[15px] text-muted">{dish.restaurant_name}</div>
        <div className="text-[15px] font-medium">
          {formatPrice(dish.price)} · {dish.rating.toFixed(1)} rated
          {dish.eta_minutes !== null && ` · ${dish.eta_minutes} min`}
        </div>
      </div>
      {children}
    </div>
  );
}
