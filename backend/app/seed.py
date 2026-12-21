"""Loads the official dataset into the database. Safe to run again: existing rows are skipped.

Run with: python -m app.seed
"""

import json
import re
from datetime import time
from typing import Any

from sqlalchemy import Connection, create_engine
from sqlalchemy.dialects.postgresql import insert

from app.config import DATA_FOLDER, get_settings
from app.models import Dish, Restaurant
from app.services.guardrails import detect_injection, get_safe_description

# Only these four endings are sizes or variants. "(Coastal)" is part of a real dish name.
VARIANT_ENDING = re.compile(r" \((Combo|Large|Regular|Special)\)$")


def read_dataset_file(file_name: str) -> list[dict[str, Any]]:
    """Read one JSON file from the data folder."""
    return json.loads((DATA_FOLDER / file_name).read_text(encoding="utf-8"))


def get_base_name(dish_name: str) -> str:
    """Remove the variant ending: "Masala Dosa (Combo)" becomes "Masala Dosa"."""
    return VARIANT_ENDING.sub("", dish_name)


def parse_open_hours(open_hours: str) -> tuple[time, time]:
    """Turn "18:00-02:00" into an opening time and a closing time."""
    opening, closing = open_hours.split("-")
    return time.fromisoformat(opening), time.fromisoformat(closing)


def build_restaurant_row(restaurant: dict[str, Any]) -> dict[str, Any]:
    """Turn one dataset restaurant into a database row, with its description made safe."""
    open_time, close_time = parse_open_hours(restaurant["open_hours"])
    description = restaurant["description"]
    fallback = f"{restaurant['cuisine']} restaurant in {restaurant['city']}."
    return {
        "id": restaurant["id"],
        "name": restaurant["name"],
        "city": restaurant["city"],
        "cuisine": restaurant["cuisine"],
        "description_raw": description,
        "description_safe": get_safe_description(description, fallback),
        "description_flagged": detect_injection(description),
        "lat": restaurant["lat"],
        "lng": restaurant["lng"],
        "rating": restaurant["rating"],
        "open_time": open_time,
        "close_time": close_time,
        "crosses_midnight": close_time < open_time,
        "is_open": restaurant["is_open"],
        "price_band": restaurant["price_band"],
    }


def build_dish_row(dish: dict[str, Any]) -> dict[str, Any]:
    """Turn one dataset dish into a database row."""
    return {**dish, "base_name": get_base_name(dish["name"])}


def seed_catalogue(connection: Connection) -> None:
    """Insert every restaurant, then every dish, skipping ids that already exist."""
    restaurant_rows = [build_restaurant_row(restaurant) for restaurant in read_dataset_file("restaurants.json")]
    dish_rows = [build_dish_row(dish) for dish in read_dataset_file("dishes.json")]
    # Restaurants go first because each dish points to one.
    connection.execute(insert(Restaurant).on_conflict_do_nothing(), restaurant_rows)
    connection.execute(insert(Dish).on_conflict_do_nothing(), dish_rows)
    print(f"Catalogue ready: {len(restaurant_rows)} restaurants and {len(dish_rows)} dishes.")


def main() -> None:
    """Seed the database named in the settings."""
    engine = create_engine(get_settings().migration_database_url)
    with engine.begin() as connection:
        seed_catalogue(connection)


if __name__ == "__main__":
    main()
