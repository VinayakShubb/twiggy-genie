/** Finds the photo for a dish. The dataset has none, so these were made for Twiggy, one for each of the 46 dishes. */

import { DISHES, type DishDetails } from "./dishes";

/** "Masala Dosa (Large)" and "Masala Dosa" are the same dish. */
function findDish(dishName: string): DishDetails | undefined {
  return DISHES[dishName.split(" (")[0]];
}

export function getDishPicture(dishName: string): string {
  return findDish(dishName)?.picture ?? "/dishes/veg-thali-coastal.webp";
}

export function getIngredients(dishName: string): string {
  return findDish(dishName)?.ingredients ?? "ingredients the restaurant has not listed";
}

/** Pictures on the restaurants screen, and the search each one runs. */
export const CRAVINGS = [
  { name: "Dosa", picture: "/dishes/masala-dosa.webp" },
  { name: "Biryani", picture: "/dishes/veg-dum-biryani.webp" },
  { name: "Paneer", picture: "/dishes/paneer-butter-masala.webp" },
  { name: "Noodles", picture: "/dishes/veg-hakka-noodles.webp" },
  { name: "Paratha", picture: "/dishes/aloo-paratha.webp" },
  { name: "Pav bhaji", picture: "/dishes/pav-bhaji.webp" },
  { name: "Idli", picture: "/dishes/idli-sambar.webp" },
  { name: "Salad", picture: "/dishes/quinoa-salad.webp" },
  { name: "Dessert", picture: "/dishes/gulab-jamun.webp" },
];
