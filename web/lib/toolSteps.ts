/** Turns Genie's tool calls into short lines that a person can read. */

import type { Cart, DishSummary, MenuDish, Order, Preview, Profile, RestaurantResult } from "./types";

/** One tool call. `result` is null while it is still running. */
export type ToolStep = { id: string; name: string; input: string; result: string | null; isRefused: boolean };

export type ToolCall = { id: string; name: string; arguments: Record<string, unknown> };
export type ToolAnswer = {
  id: string;
  ok: boolean;
  result: {
    error?: { message: string } | null;
    restaurants?: RestaurantResult[];
    alternatives?: DishSummary[];
    filtered_note?: string | null;
    dishes?: MenuDish[];
    cart?: Cart | null;
    preview?: Preview | null;
    order?: Order | null;
    profile?: Profile | null;
  };
};

/** Long random ids say nothing to a reader, so only their start is shown. */
const MAX_VALUE_LENGTH = 40;

export function startStep({ id, name, arguments: input }: ToolCall): ToolStep {
  const values = Object.entries(input).map(([key, value]) => `${key}: ${shorten(String(value))}`);
  return { id, name, input: values.join(", "), result: null, isRefused: false };
}

export function finishStep(step: ToolStep, answer: ToolAnswer): ToolStep {
  return { ...step, result: describeResult(answer), isRefused: !answer.ok };
}

function shorten(text: string): string {
  if (text.startsWith("cf_")) return `${text.slice(0, 9)}…`;
  return text.length > MAX_VALUE_LENGTH ? `${text.slice(0, MAX_VALUE_LENGTH)}…` : text;
}

function describeResult({ ok, result }: ToolAnswer): string {
  if (!ok) return `Refused: ${result.error?.message ?? "no reason given"}`;
  if (result.preview) return `Total ₹${result.preview.total}, needs a yes`;
  if (result.order) return `₹${result.order.total}, ${result.order.status}`;
  if (result.cart) {
    const count = result.cart.items.reduce((sum, line) => sum + line.quantity, 0);
    return count > 0 ? `Cart: ${countThings(count, "item")}, ₹${result.cart.subtotal}` : "The cart is empty";
  }
  if (result.restaurants?.length) return `Found ${countThings(result.restaurants.length, "restaurant")}`;
  if (result.restaurants) {
    const suggestions = countThings(result.alternatives?.length ?? 0, "suggestion");
    // The note reads "13 matching dishes hidden: 13 contain dairy." The dish exists, so "no match" would be wrong.
    const reason = result.filtered_note?.match(/hidden: ([^.]+)\./)?.[1];
    return reason ? `Left out: ${reason}. ${suggestions}` : `No match, ${suggestions}`;
  }
  if (result.dishes?.length) {
    const allowed = result.dishes.filter((dish) => dish.allowed_for_you).length;
    return `${result.dishes.length} dishes, ${allowed} suit you`;
  }
  if (result.profile) {
    const { diet, allergens, city } = result.profile;
    const avoided = allergens.map((allergen) => allergen.replace("_", " ")).join(", ");
    return `${city}, ${diet}, ${avoided ? `avoids ${avoided}` : "no allergies"}`;
  }
  return "Done";
}

function countThings(count: number, thing: string): string {
  return `${count} ${thing}${count === 1 ? "" : "s"}`;
}
