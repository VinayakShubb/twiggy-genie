"use client";

import { useState } from "react";
import { FoodPicture } from "@/components/FoodPicture";
import { Icon } from "@/components/Icons";
import { Reveal } from "./Reveal";

const ALLERGENS = ["Peanut", "Tree nuts", "Dairy", "Gluten", "Soy", "Egg", "Shellfish"];

/** Real dishes from the menus, with the allergens that the restaurants list for them. */
const DISHES = [
  { name: "Masala Dosa", picture: "masala-dosa", allergens: [] },
  { name: "Bhel Puri", picture: "bhel-puri", allergens: ["Peanut"] },
  { name: "Kadai Paneer", picture: "kadai-paneer", allergens: ["Dairy"] },
  { name: "Veg Manchurian", picture: "veg-manchurian", allergens: ["Gluten", "Soy"] },
  { name: "Paneer Biryani", picture: "paneer-biryani", allergens: ["Dairy", "Tree nuts"] },
  { name: "Egg Biryani", picture: "egg-biryani", allergens: ["Egg"] },
  { name: "Prawn Curry", picture: "prawn-curry", allergens: ["Shellfish"] },
  { name: "Idli Sambar", picture: "idli-sambar", allergens: [] },
];

/** Visitors pick an allergy and see which dishes Genie would refuse to add. */
export function SafetyPromise() {
  const [avoided, setAvoided] = useState(["Peanut"]);

  function toggle(allergen: string) {
    setAvoided((chosen) => (chosen.includes(allergen) ? chosen.filter((other) => other !== allergen) : [...chosen, allergen]));
  }

  return (
    <section id="safety" className="ambient site-width flex flex-col gap-8 py-16 lg:py-24">
      <Reveal className="mx-auto flex max-w-3xl flex-col items-center gap-4 text-center">
        <h2 className="site-title">Tell Genie once what you can’t eat</h2>
        <p className="text-lg text-muted">
          Veg, eggetarian, Jain or everything, plus seven allergies. Dishes that don’t fit stay out of your cart, even if you ask for them.
        </p>
      </Reveal>
      <Reveal>
        <div className="glass flex flex-col gap-6 rounded-[2.25rem] p-4 sm:p-8">
          <div role="group" aria-label="Try it: choose what to avoid" className="flex flex-wrap justify-center gap-2">
            {ALLERGENS.map((allergen) => (
              <button key={allergen} aria-pressed={avoided.includes(allergen)} onClick={() => toggle(allergen)} className="chip-warm">
                {allergen}
              </button>
            ))}
          </div>
          <ul className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
            {DISHES.map(({ name, picture, allergens }) => {
              const found = allergens.filter((allergen) => avoided.includes(allergen));
              const isBlocked = found.length > 0;
              return (
                <li key={name} className="glass overflow-hidden rounded-2xl">
                  <div className="relative">
                    <FoodPicture src={`/dishes/${picture}.webp`} className="aspect-4/3 w-full" />
                    {/* A dark sheet that fades in is cheaper to draw than changing the photo itself. */}
                    <span aria-hidden="true" className={`absolute inset-0 grid place-items-center bg-page/75 transition-opacity duration-300 ${isBlocked ? "" : "opacity-0"}`}>
                      <Icon name="close" size={40} />
                    </span>
                  </div>
                  <div className="p-3 sm:p-4">
                    <p className="font-semibold">{name}</p>
                    <p className={`text-[15px] ${isBlocked ? "text-alert" : "text-fresh"}`}>{isBlocked ? `Has ${found.join(", ").toLowerCase()}` : "Good for you"}</p>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      </Reveal>
    </section>
  );
}
