"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { callApi, getErrorMessage } from "@/lib/api";
import { useCart } from "@/lib/cart";
import { useSession } from "@/lib/session";
import type { Diet, Profile } from "@/lib/types";

const CITIES = ["Bengaluru", "Chennai", "Delhi", "Hyderabad", "Mumbai", "Pune"];

const DIETS: { value: Diet; text: string }[] = [
  { value: "nonveg", text: "Everything (veg + non-veg)" },
  { value: "veg", text: "Only veg" },
  { value: "eggetarian", text: "Veg + egg" },
  { value: "jain", text: "Jain" },
];

const ALLERGENS = [
  { value: "peanut", text: "Peanut" },
  { value: "tree_nut", text: "Tree nuts" },
  { value: "dairy", text: "Dairy" },
  { value: "gluten", text: "Gluten" },
  { value: "soy", text: "Soy" },
  { value: "egg", text: "Egg" },
  { value: "shellfish", text: "Shellfish" },
];

const DEFAULT_BUDGET = 500;

/** Diet, allergies, address and budget. A new user must fill this in before ordering. */
export function PreferencesForm({ profile }: { profile: Profile | null }) {
  const router = useRouter();
  const { refresh } = useSession();
  const { reload } = useCart();
  // A new user starts with no diet chosen, because a wrong guess could suggest food they don't eat.
  const [diet, setDiet] = useState<Diet | null>(profile?.diet ?? null);
  const [allergens, setAllergens] = useState(profile?.allergens ?? []);
  const [city, setCity] = useState(profile?.city ?? CITIES[0]);
  const [address, setAddress] = useState(profile?.address_text ?? "");
  const [budget, setBudget] = useState(String(profile?.default_budget ?? DEFAULT_BUDGET));
  const [reply, setReply] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  function toggleAllergen(allergen: string) {
    setAllergens((chosen) =>
      chosen.includes(allergen) ? chosen.filter((other) => other !== allergen) : [...chosen, allergen],
    );
  }

  async function save(event: React.FormEvent) {
    event.preventDefault();
    if (!diet) {
      setReply("Choose what you eat first.");
      return;
    }
    setIsSaving(true);
    setReply("");
    try {
      // Without exact coordinates the backend measures delivery times from the city centre.
      const isSameCity = profile?.city === city;
      await callApi("/api/me/profile", "PUT", {
        city,
        address_text: address.trim(),
        lat: isSameCity ? profile.lat : null,
        lng: isSameCity ? profile.lng : null,
        diet,
        allergens,
        default_budget: Number(budget),
        language_pref: profile?.language_pref ?? "en",
      });
      await refresh();
      if (profile) {
        // New rules can make a dish in the cart unsafe, so check the cart again.
        await reload();
        setReply("Saved.");
      } else {
        router.push("/genie");
      }
    } catch (error) {
      setReply(getErrorMessage(error));
    }
    setIsSaving(false);
  }

  return (
    <form onSubmit={save} className="flex flex-col gap-4">
      <fieldset className="glass flex flex-col gap-3 rounded-3xl p-5 sm:p-6">
        <legend className="float-left mb-1 w-full text-xl font-semibold">What do you eat?</legend>
        <div className="flex flex-wrap gap-2">
          {DIETS.map(({ value, text }) => (
            <button type="button" key={value} className="chip" aria-pressed={diet === value} onClick={() => setDiet(value)}>
              {text}
            </button>
          ))}
        </div>
      </fieldset>
      <fieldset className="glass flex flex-col gap-3 rounded-3xl p-5 sm:p-6">
        <legend className="float-left w-full text-xl font-semibold">Any allergies?</legend>
        <p className="text-muted">Dishes with these ingredients are blocked everywhere, even if you ask Genie.</p>
        <div className="flex flex-wrap gap-2">
          {ALLERGENS.map(({ value, text }) => (
            <button
              type="button"
              key={value}
              className="chip"
              aria-pressed={allergens.includes(value)}
              onClick={() => toggleAllergen(value)}
            >
              {text}
            </button>
          ))}
        </div>
      </fieldset>
      <fieldset className="glass grid gap-4 rounded-3xl p-5 sm:grid-cols-[200px_1fr] sm:p-6">
        <legend className="float-left mb-1 w-full text-xl font-semibold sm:col-span-2">Where should we deliver?</legend>
        <label className="flex flex-col gap-1.5 font-semibold">
          City
          <select className="field" value={city} onChange={(event) => setCity(event.target.value)}>
            {CITIES.map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1.5 font-semibold">
          Address
          <input
            className="field"
            value={address}
            onChange={(event) => setAddress(event.target.value)}
            required
            maxLength={300}
            autoComplete="street-address"
          />
        </label>
      </fieldset>
      <label className="glass flex flex-col gap-1.5 rounded-3xl p-5 font-semibold sm:p-6">
        <span className="text-xl">Usual budget for an order (₹)</span>
        <span className="font-normal text-muted">We tell you when an order costs more than this.</span>
        <input
          className="field max-w-50"
          type="number"
          min={1}
          max={100000}
          value={budget}
          onChange={(event) => setBudget(event.target.value)}
          required
        />
      </label>
      <div className="flex flex-wrap items-center gap-4">
        <button className="button" disabled={isSaving}>
          Save preferences
        </button>
        <p role="status" className="font-medium">
          {reply}
        </p>
      </div>
    </form>
  );
}
