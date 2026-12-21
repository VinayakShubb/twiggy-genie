"""The six cities Twiggy delivers in, and the centre point of each."""

from typing import NamedTuple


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
