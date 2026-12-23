/** What each of the 46 dishes looks like and is usually made with. The dataset has neither, so both are ours.
    Ingredients were checked against the dataset: none names an allergen the dataset does not list for that dish. */

export type DishDetails = { picture: string; ingredients: string };

export const DISHES: Record<string, DishDetails> = {
  "Aloo Paratha": {
    picture: "/dishes/aloo-paratha.webp",
    ingredients: "wheat flour, potato, green chilli, coriander, butter",
  },
  "Bhel Puri": {
    picture: "/dishes/bhel-puri.webp",
    ingredients: "puffed rice, gram flour sev, peanuts, onion, tomato, tamarind, coriander",
  },
  "Butter Chicken": {
    picture: "/dishes/butter-chicken.webp",
    ingredients: "chicken, tomato, butter, cream, ginger, garlic, kasuri methi",
  },
  "Chettinad Chicken": {
    picture: "/dishes/chettinad-chicken.webp",
    ingredients: "chicken, coconut, black pepper, star anise, fennel, dry red chilli, curry leaves",
  },
  "Chicken Kathi Roll": {
    picture: "/dishes/chicken-kathi-roll.webp",
    ingredients: "chicken, wheat paratha, egg, onion, green chilli, lime",
  },
  "Chilli Paneer": {
    picture: "/dishes/chilli-paneer.webp",
    ingredients: "paneer, capsicum, onion, green chilli, garlic, soy sauce",
  },
  "Chocolate Brownie": {
    picture: "/dishes/chocolate-brownie.webp",
    ingredients: "dark chocolate, butter, eggs, refined flour, cocoa, sugar",
  },
  "Chole Bhature": {
    picture: "/dishes/chole-bhature.webp",
    ingredients: "chickpeas, refined flour, onion, tomato, dried amla, anardana",
  },
  "Crab Masala": {
    picture: "/dishes/crab-masala.webp",
    ingredients: "crab, onion, tomato, coconut, black pepper, garlic, curry leaves",
  },
  Dabeli: {
    picture: "/dishes/dabeli.webp",
    ingredients: "pav, potato, dabeli masala, masala peanuts, pomegranate, tamarind, sev",
  },
  "Dal Makhani": {
    picture: "/dishes/dal-makhani.webp",
    ingredients: "black urad dal, rajma, butter, cream, tomato, garlic",
  },
  "Egg Biryani": {
    picture: "/dishes/egg-biryani.webp",
    ingredients: "basmati rice, eggs, fried onion, mint, green chilli, whole spices",
  },
  "Egg Fried Rice": {
    picture: "/dishes/egg-fried-rice.webp",
    ingredients: "rice, eggs, spring onion, beans, soy sauce, white pepper",
  },
  "Fish Fry": {
    picture: "/dishes/fish-fry.webp",
    ingredients: "fish, red chilli, turmeric, rice flour, lemon, curry leaves",
  },
  "Fruit Custard": {
    picture: "/dishes/fruit-custard.webp",
    ingredients: "milk, custard powder, apple, banana, grapes, pomegranate",
  },
  "Grilled Chicken Bowl": {
    picture: "/dishes/grilled-chicken-bowl.webp",
    ingredients: "chicken breast, brown rice, broccoli, carrot, sweet corn, lemon, pepper",
  },
  "Gulab Jamun": {
    picture: "/dishes/gulab-jamun.webp",
    ingredients: "khoya, refined flour, sugar, cardamom, rose water",
  },
  "Hyderabadi Chicken Biryani": {
    picture: "/dishes/hyderabadi-chicken-biryani.webp",
    ingredients: "basmati rice, chicken, fried onion, mint, saffron, green chilli, whole spices",
  },
  "Idli Sambar": {
    picture: "/dishes/idli-sambar.webp",
    ingredients: "rice, urad dal, toor dal, tomato, drumstick, tamarind, curry leaves",
  },
  "Jeera Rice": {
    picture: "/dishes/jeera-rice.webp",
    ingredients: "basmati rice, cumin seeds, bay leaf, coriander",
  },
  "Kadai Paneer": {
    picture: "/dishes/kadai-paneer.webp",
    ingredients: "paneer, capsicum, onion, tomato, coriander seeds, dry red chilli",
  },
  "Kung Pao Chicken": {
    picture: "/dishes/kung-pao-chicken.webp",
    ingredients: "chicken, peanuts, dry red chilli, spring onion, garlic, soy sauce",
  },
  "Lemon Rice": {
    picture: "/dishes/lemon-rice.webp",
    ingredients: "rice, lemon, peanuts, mustard seeds, curry leaves, turmeric, green chilli",
  },
  "Masala Dosa": {
    picture: "/dishes/masala-dosa.webp",
    ingredients: "rice, urad dal, potato, onion, mustard seeds, curry leaves, green chilli",
  },
  "Medu Vada": {
    picture: "/dishes/medu-vada.webp",
    ingredients: "urad dal, black pepper, curry leaves, green chilli, coconut chutney",
  },
  "Millet Khichdi": {
    picture: "/dishes/millet-khichdi.webp",
    ingredients: "foxtail millet, moong dal, peas, turmeric, cumin, curry leaves",
  },
  "Mutton Biryani": {
    picture: "/dishes/mutton-biryani.webp",
    ingredients: "basmati rice, mutton, fried onion, mint, black cardamom, saffron",
  },
  "Mysore Masala Dosa": {
    picture: "/dishes/mysore-masala-dosa.webp",
    ingredients: "rice, urad dal, red chilli and garlic chutney, potato, onion, curry leaves",
  },
  "Paneer Biryani": {
    picture: "/dishes/paneer-biryani.webp",
    ingredients: "basmati rice, paneer, curd, cashews, fried onion, mint, saffron",
  },
  "Paneer Butter Masala": {
    picture: "/dishes/paneer-butter-masala.webp",
    ingredients: "paneer, tomato, butter, cream, cardamom, kasuri methi",
  },
  "Paneer Tikka Salad": {
    picture: "/dishes/paneer-tikka-salad.webp",
    ingredients: "paneer, lettuce, cucumber, capsicum, onion, lemon, tikka spices",
  },
  "Pani Puri": {
    picture: "/dishes/pani-puri.webp",
    ingredients: "semolina and wheat puris, potato, chickpeas, mint, tamarind, green chilli",
  },
  "Pav Bhaji": {
    picture: "/dishes/pav-bhaji.webp",
    ingredients: "potato, tomato, peas, cauliflower, butter, pav, onion",
  },
  "Peanut Chikki": {
    picture: "/dishes/peanut-chikki.webp",
    ingredients: "peanuts, jaggery, cardamom",
  },
  "Prawn Curry": {
    picture: "/dishes/prawn-curry.webp",
    ingredients: "prawns, coconut milk, kokum, red chilli, turmeric, curry leaves",
  },
  "Quinoa Salad": {
    picture: "/dishes/quinoa-salad.webp",
    ingredients: "quinoa, almonds, cucumber, tomato, pomegranate, mint, lemon",
  },
  Rasmalai: {
    picture: "/dishes/rasmalai.webp",
    ingredients: "chenna, milk, saffron, cardamom, pistachios",
  },
  "Rava Upma": {
    picture: "/dishes/rava-upma.webp",
    ingredients: "roasted semolina, cashews, mustard seeds, curry leaves, green chilli, lemon",
  },
  "Rogan Josh": {
    picture: "/dishes/rogan-josh.webp",
    ingredients: "mutton, Kashmiri chilli, fennel, dry ginger, cardamom, cloves",
  },
  "Schezwan Fried Rice": {
    picture: "/dishes/schezwan-fried-rice.webp",
    ingredients: "rice, Schezwan chilli and garlic sauce, carrot, beans, spring onion, soy sauce",
  },
  "Sprouts Chaat": {
    picture: "/dishes/sprouts-chaat.webp",
    ingredients: "moong sprouts, cucumber, tomato, pomegranate, lemon, coriander, chaat masala",
  },
  "Vada Pav": {
    picture: "/dishes/vada-pav.webp",
    ingredients: "potato, gram flour, pav, garlic and peanut chutney, green chilli",
  },
  "Veg Dum Biryani": {
    picture: "/dishes/veg-dum-biryani.webp",
    ingredients: "basmati rice, carrot, beans, peas, cauliflower, cashews, mint, saffron",
  },
  "Veg Hakka Noodles": {
    picture: "/dishes/veg-hakka-noodles.webp",
    ingredients: "wheat noodles, cabbage, carrot, capsicum, spring onion, soy sauce",
  },
  "Veg Manchurian": {
    picture: "/dishes/veg-manchurian.webp",
    ingredients: "cabbage, carrot, refined flour, garlic, ginger, soy sauce, spring onion",
  },
  "Veg Thali": {
    picture: "/dishes/veg-thali-coastal.webp",
    ingredients: "rice, toor dal, seasonal vegetables, coconut, kokum, curd, buttermilk",
  },
};
