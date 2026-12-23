"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { DishCard } from "@/components/DishCard";
import { FoodPicture } from "@/components/FoodPicture";
import { GenieBar } from "@/components/GenieBar";
import { Icon } from "@/components/Icons";
import { QuantityButtons } from "@/components/QuantityButtons";
import { RestaurantCard } from "@/components/RestaurantCard";
import { Loading, Problem } from "@/components/Status";
import { useChat } from "@/lib/chat";
import { CRAVINGS } from "@/lib/food";
import type { SearchResponse } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

const IDEAS = ["Something spicy under ₹300", "Something light for lunch", "Show me desserts"];

/** Each filter is one setting of the backend's search. */
const FILTERS = [
  { text: "Rated 4.5 and up", setting: "min_rating", value: "4.5" },
  { text: "Under 30 min", setting: "max_eta_minutes", value: "30" },
  { text: "Dishes under ₹200", setting: "max_price", value: "200" },
];

/** Every city has 20 restaurants, so one request is enough. */
const RESTAURANT_LIMIT = "20";

export default function HomePage() {
  const router = useRouter();
  const { send, progress } = useChat();
  const [craving, setCraving] = useState("");
  const [chosenFilters, setChosenFilters] = useState<string[]>([]);

  const settings = new URLSearchParams({ limit: RESTAURANT_LIMIT });
  if (craving) settings.set("query", craving);
  for (const { setting, value } of FILTERS) {
    if (chosenFilters.includes(setting)) settings.set(setting, value);
  }
  const { answer, problem, reload } = useLoad<SearchResponse>(`/api/restaurants?${settings}`);

  function toggleFilter(setting: string) {
    setChosenFilters((chosen) =>
      chosen.includes(setting) ? chosen.filter((other) => other !== setting) : [...chosen, setting],
    );
  }

  return (
    <div className="page flex flex-col gap-10 pt-5">
      <section className="grid overflow-hidden rounded-3xl bg-brand-soft lg:grid-cols-[1.25fr_1fr]">
        <div className="flex flex-col gap-5 px-5 py-7 sm:px-12 sm:py-13">
          <h1 className="text-3xl font-bold tracking-tight sm:text-[44px]">What are you craving?</h1>
          <GenieBar placeholder="Tell Genie what you want" onSend={() => router.push("/genie")} />
          <div className="flex flex-wrap gap-2">
            {IDEAS.map((idea) => (
              <button
                key={idea}
                className="chip"
                disabled={progress !== null}
                onClick={() => {
                  send(idea);
                  router.push("/genie");
                }}
              >
                {idea}
              </button>
            ))}
          </div>
          <p className="flex items-center gap-2 text-muted">
            <Icon name="shield" size={18} />
            Every dish is checked against your diet and allergies
          </p>
        </div>
        <div className="relative hidden min-h-80 lg:block">
          <FoodPicture src="/food/paneer.svg" className="absolute -top-[14%] -right-[6%] aspect-square w-[62%] rounded-full" />
          <FoodPicture src="/food/dosa.svg" className="absolute -bottom-[12%] left-[2%] aspect-square w-[54%] rounded-full" />
        </div>
      </section>

      <section className="flex flex-col gap-4">
        <h2 className="title">Pick a craving</h2>
        <div className="flex gap-4 overflow-x-auto p-1 lg:justify-between">
          {CRAVINGS.map(({ name, picture }) => (
            <button
              key={name}
              aria-pressed={craving === name}
              onClick={() => setCraving(craving === name ? "" : name)}
              className="group flex shrink-0 flex-col items-center gap-2 font-medium aria-pressed:font-bold aria-pressed:text-brand-dark"
            >
              <FoodPicture
                src={picture}
                className="size-20 rounded-full ring-brand ring-offset-2 group-aria-pressed:ring-3 lg:size-28"
              />
              {name}
            </button>
          ))}
        </div>
      </section>

      <section className="flex flex-col gap-5">
        <h2 className="title">{craving ? `${craving} near you` : "Restaurants near you"}</h2>
        <div className="flex gap-2 overflow-x-auto p-1">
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

/** The restaurants that match, or safe dishes to try when none do. */
function Results({ answer }: { answer: SearchResponse }) {
  return (
    <>
      {answer.filtered_note && <p className="text-muted">{answer.filtered_note}</p>}
      <div className="grid gap-x-6 gap-y-8 sm:grid-cols-2 lg:grid-cols-4">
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
