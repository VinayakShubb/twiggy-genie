"use client";

import { useState } from "react";
import { DishCard } from "@/components/DishCard";
import { FoodPicture } from "@/components/FoodPicture";
import { QuantityButtons } from "@/components/QuantityButtons";
import { RestaurantCard } from "@/components/RestaurantCard";
import { Slider } from "@/components/Slider";
import { Loading, Problem } from "@/components/Status";
import { CRAVINGS } from "@/lib/food";
import type { RestaurantResult, SearchResponse } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

/** Each filter is one setting of the backend's search. */
const FILTERS = [
  { text: "Rated 4.5 and up", setting: "min_rating", value: "4.5" },
  { text: "Under 30 min", setting: "max_eta_minutes", value: "30" },
  { text: "Dishes under ₹200", setting: "max_price", value: "200" },
];

/** Every city has 20 restaurants, so one request is enough. */
const RESTAURANT_LIMIT = "20";
const ROW_LENGTH = 10;

/** Every restaurant in the user's city, for people who would rather look around than ask Genie. */
export default function RestaurantsPage() {
  const [craving, setCraving] = useState("");
  const [chosenFilters, setChosenFilters] = useState<string[]>([]);

  const settings = new URLSearchParams({ limit: RESTAURANT_LIMIT });
  if (craving) settings.set("query", craving);
  for (const { setting, value } of FILTERS) {
    if (chosenFilters.includes(setting)) settings.set(setting, value);
  }
  const { answer, problem, reload } = useLoad<SearchResponse>(`/api/restaurants?${settings}`);

  const isBrowsing = !craving && chosenFilters.length === 0;

  function toggleFilter(setting: string) {
    setChosenFilters((chosen) =>
      chosen.includes(setting) ? chosen.filter((other) => other !== setting) : [...chosen, setting],
    );
  }

  return (
    <div className="page flex flex-col gap-10 pt-5">
      <section className="flex flex-col gap-4">
        <h1 className="title">Pick a craving</h1>
        <Slider label="Cravings">
          {CRAVINGS.map(({ name, picture }) => (
            <button
              key={name}
              aria-pressed={craving === name}
              onClick={() => setCraving(craving === name ? "" : name)}
              className="group w-34 shrink-0 snap-start text-left font-semibold aria-pressed:text-accent sm:w-44"
            >
              <span className="mb-2 block overflow-hidden rounded-2xl ring-accent group-aria-pressed:ring-3">
                <FoodPicture
                  src={picture}
                  className="aspect-3/4 w-full transition-transform duration-500 group-hover:scale-108"
                />
              </span>
              {name}
            </button>
          ))}
        </Slider>
      </section>

      {isBrowsing && answer && <Highlights restaurants={answer.restaurants} />}

      <section className="flex flex-col gap-5">
        <h2 className="title">{craving ? `${craving} near you` : "All restaurants near you"}</h2>
        <div className="flex gap-2 overflow-x-auto p-1 [scrollbar-width:none]">
          {craving && (
            <button className="chip" aria-pressed="true" onClick={() => setCraving("")}>
              {craving} ×
            </button>
          )}
          {FILTERS.map(({ text, setting }) => (
            <button
              key={setting}
              className="chip"
              aria-pressed={chosenFilters.includes(setting)}
              onClick={() => toggleFilter(setting)}
            >
              {text}
            </button>
          ))}
        </div>
        {!answer && !problem && <Loading text="Finding restaurants" />}
        {!answer && problem && <Problem message={problem} onRetry={reload} />}
        {answer && <Results answer={answer} />}
      </section>
    </div>
  );
}

/** Two rows to slide through, shown while nothing is filtered. */
function Highlights({ restaurants }: { restaurants: RestaurantResult[] }) {
  // A restaurant without a known delivery time goes last.
  const quickest = restaurants.toSorted((first, second) => (first.eta_minutes ?? Infinity) - (second.eta_minutes ?? Infinity));
  const topRated = restaurants.toSorted((first, second) => second.rating - first.rating);
  return [
    { title: "Quickest to reach you", row: quickest },
    { title: "Top rated in your city", row: topRated },
  ].map(({ title, row }) => (
    <section key={title} className="flex flex-col gap-3">
      <h2 className="title">{title}</h2>
      <Slider label={title}>
        {row.slice(0, ROW_LENGTH).map((restaurant) => (
          <div key={restaurant.id} className="w-64 shrink-0 snap-start sm:w-76">
            <RestaurantCard restaurant={restaurant} />
          </div>
        ))}
      </Slider>
    </section>
  ));
}

/** The restaurants that match, or safe dishes to try when none do. */
function Results({ answer }: { answer: SearchResponse }) {
  return (
    <>
      {answer.filtered_note && <p className="text-muted">{answer.filtered_note}</p>}
      <div className="grid gap-x-6 gap-y-8 sm:grid-cols-2 lg:grid-cols-4 2xl:grid-cols-5">
        {answer.restaurants.map((restaurant) => (
          <RestaurantCard key={restaurant.id} restaurant={restaurant} />
        ))}
      </div>
      {answer.alternatives.length > 0 && <p className="font-semibold">You could try one of these:</p>}
      {answer.alternatives.map((dish) => (
        <DishCard key={dish.id} dish={dish}>
          <QuantityButtons dishId={dish.id} dishName={dish.name} />
        </DishCard>
      ))}
    </>
  );
}
