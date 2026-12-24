/** The shapes the backend sends. They match backend/app/schemas.py. */

export type Diet = "veg" | "eggetarian" | "jain" | "nonveg";

export type Profile = {
  city: string;
  address_text: string;
  lat: number;
  lng: number;
  diet: Diet;
  allergens: string[];
  default_budget: number;
  language_pref: string;
};

export type Me = {
  user: { id: string; email: string; name: string };
  profile: Profile | null;
};

export type DishSummary = {
  id: string;
  name: string;
  restaurant_id: string;
  restaurant_name: string;
  price: number;
  veg_type: string;
  spice_level: number;
  rating: number;
  eta_minutes: number | null;
};

export type RestaurantResult = {
  id: string;
  name: string;
  cuisine: string;
  rating: number;
  eta_minutes: number | null;
  distance_km: number | null;
  open_now: boolean;
  matching_dishes: DishSummary[];
};

export type SearchResponse = {
  restaurants: RestaurantResult[];
  filtered_note: string | null;
  alternatives: DishSummary[];
};

export type MenuDish = {
  id: string;
  name: string;
  veg_type: string;
  spice_level: number;
  price: number;
  prep_minutes: number;
  rating: number;
  allowed_for_you: boolean;
  blocked_reason: string | null;
};

export type Menu = {
  restaurant: {
    id: string;
    name: string;
    city: string;
    cuisine: string;
    rating: number;
    is_open: boolean;
    open_hours: string;
    description: string;
  };
  dishes: MenuDish[];
};

export type OrderLine = {
  dish_id: string;
  name: string;
  quantity: number;
  price: number;
  line_total: number;
};

export type Cart = {
  restaurant_id: string | null;
  restaurant_name: string | null;
  items: OrderLine[];
  subtotal: number;
  eta_minutes: number | null;
  warnings: string[];
};

export type Preview = {
  confirmation_id: string;
  restaurant_name: string;
  items: OrderLine[];
  total: number;
  eta_minutes: number;
  deliver_to: string;
  warnings: string[];
  requires_second_confirmation: boolean;
  /** The whole order in one sentence, for assistants that can't show a card. */
  confirm_prompt: string;
};

export type OrderStatus = "PLACED" | "ACCEPTED" | "PREPARING" | "OUT_FOR_DELIVERY" | "DELIVERED" | "CANCELLED";

export type Order = {
  id: string;
  status: OrderStatus;
  restaurant_name: string;
  items: OrderLine[];
  total: number;
  deliver_to: string;
  placed_at: string;
  eta_remaining_minutes: number;
  timeline: { status: OrderStatus; at: string }[];
};
