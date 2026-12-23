/** Finds the picture for a dish. The dataset has no photos, so similar dishes share a drawing. */

const PICTURES: Record<string, string> = {
  "Aloo Paratha": "paratha",
  "Bhel Puri": "bhel",
  "Butter Chicken": "butterchicken",
  "Chettinad Chicken": "meatcurry",
  "Chicken Kathi Roll": "roll",
  "Chilli Paneer": "kadai",
  "Chocolate Brownie": "brownie",
  "Chole Bhature": "chole",
  "Crab Masala": "crab",
  Dabeli: "vadapav",
  "Dal Makhani": "dal",
  "Egg Biryani": "eggbiryani",
  "Egg Fried Rice": "friedrice",
  "Fish Fry": "fishfry",
  "Fruit Custard": "custard",
  "Grilled Chicken Bowl": "chickenbowl",
  "Gulab Jamun": "gulab",
  "Hyderabadi Chicken Biryani": "meatbiryani",
  "Idli Sambar": "idli",
  "Jeera Rice": "jeera",
  "Kadai Paneer": "kadai",
  "Kung Pao Chicken": "glazed",
  "Lemon Rice": "lemonrice",
  "Masala Dosa": "dosa",
  "Medu Vada": "vada",
  "Millet Khichdi": "khichdi",
  "Mutton Biryani": "meatbiryani",
  "Mysore Masala Dosa": "dosa",
  "Paneer Biryani": "paneerbiryani",
  "Paneer Butter Masala": "paneer",
  "Paneer Tikka Salad": "salad",
  "Pani Puri": "panipuri",
  "Pav Bhaji": "pavbhaji",
  "Peanut Chikki": "chikki",
  "Prawn Curry": "prawncurry",
  "Quinoa Salad": "quinoa",
  Rasmalai: "rasmalai",
  "Rava Upma": "upma",
  "Rogan Josh": "meatcurry",
  "Schezwan Fried Rice": "friedrice",
  "Sprouts Chaat": "sprouts",
  "Vada Pav": "vadapav",
  "Veg Dum Biryani": "biryani",
  "Veg Hakka Noodles": "noodles",
  "Veg Manchurian": "glazed",
  "Veg Thali": "thali",
};

/** "Masala Dosa (Large)" and "Masala Dosa" have the same picture. */
export function getDishPicture(dishName: string): string {
  const plainName = dishName.split(" (")[0];
  return `/food/${PICTURES[plainName] ?? "thali"}.svg`;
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
