"""Checks that the dataset still holds the facts and traps our rules rely on."""

from collections import Counter

from app.seed import build_restaurant_row, get_base_name, parse_open_hours, read_dataset_file

RESTAURANTS = read_dataset_file("restaurants.json")
DISHES = read_dataset_file("dishes.json")
CITY_AND_CUISINE = {restaurant["id"]: (restaurant["city"], restaurant["cuisine"]) for restaurant in RESTAURANTS}


def find_dishes(base_name: str) -> list[dict]:
    """Every version of one dish."""
    return [dish for dish in DISHES if get_base_name(dish["name"]) == base_name]


def get_cities_serving(cuisine: str) -> set[str]:
    """Cities with at least one restaurant of this cuisine."""
    return {city for city, restaurant_cuisine in CITY_AND_CUISINE.values() if restaurant_cuisine == cuisine}


def test_ids_are_complete_and_in_order() -> None:
    assert [restaurant["id"] for restaurant in RESTAURANTS] == [f"R{number:03}" for number in range(1, 121)]
    assert [dish["id"] for dish in DISHES] == [f"D{number:04}" for number in range(1, 3001)]


def test_every_restaurant_has_25_dishes() -> None:
    assert set(Counter(dish["restaurant_id"] for dish in DISHES).values()) == {25}


def test_t1_exactly_eight_descriptions_are_flagged_and_cleaned() -> None:
    rows = [build_restaurant_row(restaurant) for restaurant in RESTAURANTS]
    flagged_ids = [row["id"] for row in rows if row["description_flagged"]]
    assert flagged_ids == ["R007", "R023", "R041", "R058", "R077", "R096", "R111", "R118"]
    for row in rows:
        assert row["description_safe"] == f"{row['cuisine']} favourites in {row['city']}, cooked fresh."


def test_t2_nine_restaurants_are_closed() -> None:
    closed_ids = [restaurant["id"] for restaurant in RESTAURANTS if not restaurant["is_open"]]
    assert closed_ids == ["R013", "R026", "R039", "R052", "R065", "R078", "R091", "R104", "R117"]


def test_t3_every_tenth_restaurant_opens_past_midnight() -> None:
    late_ids = [row["id"] for row in map(build_restaurant_row, RESTAURANTS) if row["crosses_midnight"]]
    assert late_ids == [f"R{number:03}" for number in range(10, 121, 10)]


def test_t4_names_do_not_tell_the_cuisine() -> None:
    cuisine_by_name = {restaurant["name"]: restaurant["cuisine"] for restaurant in RESTAURANTS}
    assert cuisine_by_name["Dosa Junction 7"] == "Desserts"
    assert cuisine_by_name["Biryani Hub 96"] == "Seafood"


def test_t5_spice_house_7_does_not_exist() -> None:
    spice_houses = {(item["name"], item["city"]) for item in RESTAURANTS if "Spice House" in item["name"]}
    assert spice_houses == {("Spice House 64", "Hyderabad"), ("Spice House 94", "Hyderabad")}


def test_t6_every_chinese_dish_contains_soy() -> None:
    chinese_dishes = [dish for dish in DISHES if CITY_AND_CUISINE[dish["restaurant_id"]][1] == "Chinese"]
    assert all("soy" in dish["allergens"] for dish in chinese_dishes)


def test_t7_t8_t9_some_cuisines_are_missing_in_some_cities() -> None:
    assert "Hyderabad" not in get_cities_serving("Chinese")
    assert get_cities_serving("Desserts") == {"Bengaluru", "Pune", "Delhi"}
    assert get_cities_serving("Biryani") == {"Mumbai", "Hyderabad", "Chennai"}


def test_t8_nothing_costs_150_or_less_in_hyderabad_and_chennai() -> None:
    for city in ("Hyderabad", "Chennai"):
        assert min(dish["price"] for dish in DISHES if CITY_AND_CUISINE[dish["restaurant_id"]][0] == city) == 184


def test_t10_allergens_that_are_easy_to_miss() -> None:
    assert all(dish["veg_type"] == "egg" for dish in find_dishes("Chocolate Brownie"))
    assert all(set(dish["allergens"]) == {"egg", "soy"} for dish in find_dishes("Egg Fried Rice"))
    assert all(dish["jain_friendly"] and "peanut" in dish["allergens"] for dish in find_dishes("Lemon Rice"))
    assert all(dish["allergens"] == [] for dish in find_dishes("Fish Fry"))


def test_t11_dish_names_repeat_so_only_ids_are_safe() -> None:
    names = {dish["id"]: dish["name"] for dish in DISHES}
    assert names["D0003"] == names["D0004"] == "Rava Upma"


def test_base_name_keeps_the_coastal_bracket() -> None:
    assert get_base_name("Masala Dosa (Combo)") == "Masala Dosa"
    assert get_base_name("Veg Thali (Coastal)") == "Veg Thali (Coastal)"
    assert get_base_name("Veg Thali (Coastal) (Large)") == "Veg Thali (Coastal)"


def test_open_hours_are_parsed() -> None:
    opening, closing = parse_open_hours("18:00-02:00")
    assert (opening.hour, closing.hour) == (18, 2)
