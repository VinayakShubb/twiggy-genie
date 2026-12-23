/** Finds the picture for a dish. The dataset has no photos, so similar dishes share a drawing. */

import { DISHES, type DishDetails } from "./dishes";

/** "Masala Dosa (Large)" and "Masala Dosa" are the same dish. */
function findDish(dishName: string): DishDetails | undefined {
  return DISHES[dishName.split(" (")[0]];
}

export function getDishPicture(dishName: string): string {
  return `/food/${findDish(dishName)?.picture ?? "thali"}.svg`;
}

export function getIngredients(dishName: string): string {
  return findDish(dishName)?.ingredients ?? "ingredients the restaurant has not listed";
}

/** Pictures on the home screen, and the search each one runs. */
export const CRAVINGS = [
  { name: "Dosa", picture: "/food/dosa.svg" },
  { name: "Biryani", picture: "/food/biryani.svg" },
  { name: "Paneer", picture: "/food/paneer.svg" },
  { name: "Noodles", picture: "/food/noodles.svg" },
  { name: "Paratha", picture: "/food/paratha.svg" },
  { name: "Pav bhaji", picture: "/food/pavbhaji.svg" },
  { name: "Idli", picture: "/food/idli.svg" },
  { name: "Salad", picture: "/food/salad.svg" },
  { name: "Dessert", picture: "/food/gulab.svg" },
];
