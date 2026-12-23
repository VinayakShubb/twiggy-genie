/** What each of the 46 dishes looks like and is usually made with. The dataset has neither, so both are ours.
    Ingredients were checked against the dataset: none names an allergen the dataset does not list for that dish. */

export type DishDetails = { picture: string; ingredients: string };

export const DISHES: Record<string, DishDetails> = {
  "Aloo Paratha": {
    picture: "paratha",
    ingredients: "wheat flour, potato, green chilli, coriander, butter",
  },
  "Bhel Puri": {
    picture: "bhel",
    ingredients: "puffed rice, gram flour sev, peanuts, onion, tomato, tamarind, coriander",
  },
  "Butter Chicken": {
    picture: "butterchicken",
    ingredients: "chicken, tomato, butter, cream, ginger, garlic, kasuri methi",
  },
  "Chettinad Chicken": {
    picture: "meatcurry",
    ingredients: "chicken, coconut, black pepper, star anise, fennel, dry red chilli, curry leaves",
  },
  "Chicken Kathi Roll": {
    picture: "roll",
    ingredients: "chicken, wheat paratha, egg, onion, green chilli, lime",
  },
  "Chilli Paneer": {
    picture: "kadai",
    ingredients: "paneer, capsicum, onion, green chilli, garlic, soy sauce",
  },
  "Chocolate Brownie": {
    picture: "brownie",
    ingredients: "dark chocolate, butter, eggs, refined flour, cocoa, sugar",
  },
  "Chole Bhature": {
    picture: "chole",
    ingredients: "chickpeas, refined flour, onion, tomato, dried amla, anardana",
  },
  "Crab Masala": {
    picture: "crab",
    ingredients: "crab, onion, tomato, coconut, black pepper, garlic, curry leaves",
  },
  Dabeli: {
    picture: "vadapav",
    ingredients: "pav, potato, dabeli masala, masala peanuts, pomegranate, tamarind, sev",
  },
  "Dal Makhani": {
    picture: "dal",
    ingredients: "black urad dal, rajma, butter, cream, tomato, garlic",
  },
  "Egg Biryani": {
    picture: "eggbiryani",
    ingredients: "basmati rice, eggs, fried onion, mint, green chilli, whole spices",
  },
  "Egg Fried Rice": {
    picture: "friedrice",
    ingredients: "rice, eggs, spring onion, beans, soy sauce, white pepper",
  },
  "Fish Fry": {
    picture: "fishfry",
    ingredients: "fish, red chilli, turmeric, rice flour, lemon, curry leaves",
  },
  "Fruit Custard": {
    picture: "custard",
    ingredients: "milk, custard powder, apple, banana, grapes, pomegranate",
  },
  "Grilled Chicken Bowl": {
    picture: "chickenbowl",
    ingredients: "chicken breast, brown rice, broccoli, carrot, sweet corn, lemon, pepper",
  },
  "Gulab Jamun": {
    picture: "gulab",
    ingredients: "khoya, refined flour, sugar, cardamom, rose water",
  },
  "Hyderabadi Chicken Biryani": {
    picture: "meatbiryani",
    ingredients: "basmati rice, chicken, fried onion, mint, saffron, green chilli, whole spices",
  },
  "Idli Sambar": {
    picture: "idli",
    ingredients: "rice, urad dal, toor dal, tomato, drumstick, tamarind, curry leaves",
  },
  "Jeera Rice": {
    picture: "jeera",
    ingredients: "basmati rice, cumin seeds, bay leaf, coriander",
  },
  "Kadai Paneer": {
    picture: "kadai",
    ingredients: "paneer, capsicum, onion, tomato, coriander seeds, dry red chilli",
  },
  "Kung Pao Chicken": {
    picture: "glazed",
    ingredients: "chicken, peanuts, dry red chilli, spring onion, garlic, soy sauce",
  },
  "Lemon Rice": {
    picture: "lemonrice",
    ingredients: "rice, lemon, peanuts, mustard seeds, curry leaves, turmeric, green chilli",
  },
  "Masala Dosa": {
    picture: "dosa",
    ingredients: "rice, urad dal, potato, onion, mustard seeds, curry leaves, green chilli",
  },
  "Medu Vada": {
    picture: "vada",
    ingredients: "urad dal, black pepper, curry leaves, green chilli, coconut chutney",
  },
  "Millet Khichdi": {
    picture: "khichdi",
    ingredients: "foxtail millet, moong dal, peas, turmeric, cumin, curry leaves",
  },
  "Mutton Biryani": {
    picture: "meatbiryani",
    ingredients: "basmati rice, mutton, fried onion, mint, black cardamom, saffron",
  },
  "Mysore Masala Dosa": {
    picture: "dosa",
    ingredients: "rice, urad dal, red chilli and garlic chutney, potato, onion, curry leaves",
  },
  "Paneer Biryani": {
    picture: "paneerbiryani",
    ingredients: "basmati rice, paneer, curd, cashews, fried onion, mint, saffron",
  },
  "Paneer Butter Masala": {
    picture: "paneer",
    ingredients: "paneer, tomato, butter, cream, cardamom, kasuri methi",
  },
  "Paneer Tikka Salad": {
    picture: "salad",
    ingredients: "paneer, lettuce, cucumber, capsicum, onion, lemon, tikka spices",
  },
  "Pani Puri": {
    picture: "panipuri",
    ingredients: "semolina and wheat puris, potato, chickpeas, mint, tamarind, green chilli",
  },
  "Pav Bhaji": {
    picture: "pavbhaji",
    ingredients: "potato, tomato, peas, cauliflower, butter, pav, onion",
  },
  "Peanut Chikki": {
    picture: "chikki",
    ingredients: "peanuts, jaggery, cardamom",
  },
  "Prawn Curry": {
    picture: "prawncurry",
    ingredients: "prawns, coconut milk, kokum, red chilli, turmeric, curry leaves",
  },
  "Quinoa Salad": {
    picture: "quinoa",
    ingredients: "quinoa, almonds, cucumber, tomato, pomegranate, mint, lemon",
  },
  Rasmalai: {
    picture: "rasmalai",
    ingredients: "chenna, milk, saffron, cardamom, pistachios",
  },
  "Rava Upma": {
    picture: "upma",
    ingredients: "roasted semolina, cashews, mustard seeds, curry leaves, green chilli, lemon",
  },
  "Rogan Josh": {
    picture: "meatcurry",
    ingredients: "mutton, Kashmiri chilli, fennel, dry ginger, cardamom, cloves",
  },
  "Schezwan Fried Rice": {
    picture: "friedrice",
    ingredients: "rice, Schezwan chilli and garlic sauce, carrot, beans, spring onion, soy sauce",
  },
  "Sprouts Chaat": {
    picture: "sprouts",
    ingredients: "moong sprouts, cucumber, tomato, pomegranate, lemon, coriander, chaat masala",
  },
  "Vada Pav": {
    picture: "vadapav",
    ingredients: "potato, gram flour, pav, garlic and peanut chutney, green chilli",
  },
  "Veg Dum Biryani": {
    picture: "biryani",
    ingredients: "basmati rice, carrot, beans, peas, cauliflower, cashews, mint, saffron",
  },
  "Veg Hakka Noodles": {
    picture: "noodles",
    ingredients: "wheat noodles, cabbage, carrot, capsicum, spring onion, soy sauce",
  },
  "Veg Manchurian": {
    picture: "glazed",
    ingredients: "cabbage, carrot, refined flour, garlic, ginger, soy sauce, spring onion",
  },
  "Veg Thali": {
    picture: "thali",
    ingredients: "rice, toor dal, seasonal vegetables, coconut, kokum, curd, buttermilk",
  },
};
