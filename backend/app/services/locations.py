"""The six cities Twiggy delivers in, distances, and travel time."""

import math
from typing import NamedTuple

from app.config import get_settings

EARTH_RADIUS_KM = 6371


class Location(NamedTuple):
    """A point on the map."""

    lat: float
    lng: float


# Average position of each city's 20 restaurants. Used when a user gives no exact address.
CITY_CENTRES: dict[str, Location] = {
    "Bengaluru": Location(12.96801, 77.58710),
    "Mumbai": Location(19.05897, 72.87822),
    "Delhi": Location(28.62248, 77.21457),
    "Hyderabad": Location(17.38923, 78.48036),
    "Chennai": Location(13.06893, 80.27467),
    "Pune": Location(18.51159, 73.87447),
}


def get_city_centre_address(city: str) -> str:
    """Address text for a user who only told us their city."""
    return f"City centre, {city}"


def get_distance_km(start: Location, end: Location) -> float:
    """Straight-line distance over the Earth's surface (the haversine formula)."""
    start_lat, start_lng, end_lat, end_lng = map(math.radians, (*start, *end))
    lat_part = math.sin((end_lat - start_lat) / 2) ** 2
    lng_part = math.cos(start_lat) * math.cos(end_lat) * math.sin((end_lng - start_lng) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(lat_part + lng_part))


def get_travel_minutes(distance_km: float) -> int:
    """Minutes on the road at our delivery speed, rounded up."""
    return math.ceil(distance_km / get_settings().delivery_speed_kmh * 60)
