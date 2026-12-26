"""Request and response shapes shared by the REST API and the MCP server."""

import re
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from app.services.locations import CITY_CENTRES

DEFAULT_BUDGET = 500
# bcrypt reads only the first 72 bytes of a password, so a longer one is refused.
MAX_PASSWORD_BYTES = 72

OTHER_ALLERGEN_SPELLINGS: dict[str, str] = {
    "peanuts": "peanut",
    "tree_nuts": "tree_nut",
    "eggs": "egg",
}


def clean_allergen_name(value: object) -> object:
    """Accept "Tree nuts" for "tree_nut". An unknown name still fails, so no allergy is silently lost."""
    if not isinstance(value, str):
        return value
    name = value.strip().lower().replace(" ", "_").replace("-", "_")
    return OTHER_ALLERGEN_SPELLINGS.get(name, name)


def clean_diet_name(value: object) -> object:
    """Accept "Veg", "vegetarian" and "non-veg". An unknown name still fails, so no diet is silently lost."""
    if not isinstance(value, str):
        return value
    name = re.sub(r"[\s_-]", "", value.lower())
    return {"vegetarian": "veg", "nonvegetarian": "nonveg"}.get(name, name)


def clean_city_name(value: str) -> str:
    """Accept any letter case, and refuse cities we do not deliver in."""
    city = value.strip().title()
    if city == "Bangalore":
        city = "Bengaluru"
    if city not in CITY_CENTRES:
        raise ValueError(f"Twiggy delivers only in {', '.join(CITY_CENTRES)}.")
    return city


def clean_email(value: str) -> str:
    """Lower-case the email, so Shubb@x.com and shubb@x.com are one account."""
    email = value.strip().lower()
    name, at_sign, domain = email.partition("@")
    if not name or not at_sign or "." not in domain or " " in email:
        raise ValueError("Enter a valid email address.")
    return email


def check_password_size(value: str) -> str:
    """Refuse passwords longer than bcrypt can read."""
    if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError("Password is too long. Use 72 characters or fewer.")
    return value


Diet = Annotated[Literal["veg", "eggetarian", "jain", "nonveg"], BeforeValidator(clean_diet_name)]
Allergen = Annotated[
    Literal["peanut", "tree_nut", "dairy", "gluten", "soy", "egg", "shellfish"],
    BeforeValidator(clean_allergen_name),
]
City = Annotated[str, AfterValidator(clean_city_name)]
Email = Annotated[str, Field(max_length=254), AfterValidator(clean_email)]
Budget = Annotated[int, Field(gt=0, le=100_000)]


class SignupRequest(BaseModel):
    """Details needed to open an account."""

    email: Email
    password: Annotated[str, Field(min_length=8), AfterValidator(check_password_size)]
    name: str = Field(min_length=1, max_length=100)


class LoginRequest(BaseModel):
    """Email and password."""

    email: Email
    password: str


class ProfileRequest(BaseModel):
    """Everything a user can set about their address and food rules."""

    city: City
    address_text: str = Field(min_length=1, max_length=300)
    # Both may be left out. The city centre is used then.
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)
    diet: Diet
    allergens: list[Allergen] = []
    default_budget: Budget = DEFAULT_BUDGET
    language_pref: Literal["en", "hi", "hinglish"] = "en"

    @model_validator(mode="after")
    def check_location_is_complete(self) -> "ProfileRequest":
        """One coordinate without the other cannot be placed on a map."""
        if (self.lat is None) != (self.lng is None):
            raise ValueError("Send both lat and lng, or neither.")
        return self


class EvalTokenRequest(BaseModel):
    """The profile the judges' tests send to get a test user."""

    diet: Diet
    allergens: list[Allergen] = []
    city: City
    budget: Budget | None = None


class EvalTokenResponse(BaseModel):
    """A token for the new test user. Works for REST and MCP."""

    token: str


class ProfileResponse(BaseModel):
    """A saved profile."""

    model_config = ConfigDict(from_attributes=True)

    city: str
    address_text: str
    lat: float
    lng: float
    diet: Diet
    allergens: list[str]
    default_budget: int
    language_pref: str


class UserResponse(BaseModel):
    """Public account details. The password hash is never included."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    name: str


class AuthResponse(BaseModel):
    """Returned after signup and login."""

    token: str
    user: UserResponse


class MeResponse(BaseModel):
    """The logged-in user, with their profile once they have saved one."""

    user: UserResponse
    profile: ProfileResponse | None


class HealthResponse(BaseModel):
    """Shows that the app and its database are both reachable."""

    status: Literal["ok"]


class DishSummary(BaseModel):
    """A dish in search results or suggestions. Always safe for the user it is shown to."""

    id: str
    name: str
    restaurant_id: str
    restaurant_name: str
    price: int
    veg_type: str
    spice_level: int
    allergens: list[str]
    rating: float
    # None when the user browses a city we can't deliver to them from.
    eta_minutes: int | None


class ToolError(BaseModel):
    """Why a tool refused, in a sentence the assistant can show the user."""

    code: str
    message: str
    alternatives: list[DishSummary] = []


class ToolResult(BaseModel):
    """What every MCP tool returns. Refusals are data, so the assistant can read the reason."""

    ok: bool
    error: ToolError | None = None
    next_step: str | None = None


class RestaurantSummary(BaseModel):
    """A restaurant as clients see it. Only the safe description is here, never the raw one."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    city: str
    cuisine: str
    rating: float
    is_open: bool
    open_hours: str
    description: str
    description_flagged: bool


class MenuDish(BaseModel):
    """One dish on a menu, marked for this user."""

    id: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: int
    allergens: list[str]
    price: int
    prep_minutes: int
    rating: float
    allowed_for_you: bool
    blocked_reason: str | None


class MenuResponse(BaseModel):
    """A restaurant and all its dishes."""

    restaurant: RestaurantSummary
    dishes: list[MenuDish]


class MenuToolResult(ToolResult):
    """Result of the get_menu tool."""

    restaurant: RestaurantSummary | None = None
    dishes: list[MenuDish] = []


class SearchFilters(BaseModel):
    """What to look for. The user's diet and allergens always apply on top of these."""

    query: str | None = Field(default=None, max_length=200)
    cuisine: str | None = Field(default=None, max_length=50)
    veg_only: bool = False
    min_price: int | None = Field(default=None, gt=0)
    max_price: int | None = Field(default=None, gt=0)
    min_rating: float | None = Field(default=None, ge=0, le=5)
    max_eta_minutes: int | None = Field(default=None, gt=0)
    spice_min: int | None = Field(default=None, ge=0, le=5)
    spice_max: int | None = Field(default=None, ge=0, le=5)
    exclude_allergens: list[Allergen] = []
    # Used only if it is stricter than the saved diet.
    extra_diet: Diet | None = None
    city: City | None = None
    open_now: bool = False
    # The website lists a whole city, which is 20 restaurants. The MCP tool stops at 10 to keep answers short.
    limit: int = Field(default=5, ge=1, le=20)


class RestaurantResult(BaseModel):
    """A restaurant in search results, with its best matching dishes."""

    id: str
    name: str
    cuisine: str
    rating: float
    eta_minutes: int | None
    distance_km: float | None
    open_now: bool
    opens_at: str
    description: str
    description_flagged: bool
    matching_dishes: list[DishSummary]


class SearchResponse(BaseModel):
    """Search results, plus what was left out and why."""

    restaurants: list[RestaurantResult] = []
    filtered_note: str | None = None
    # Filled only when nothing matched.
    alternatives: list[DishSummary] = []
    # blocked: like a dish this user can't have. closest: shares a word with the request. popular: top rated.
    alternatives_kind: Literal["blocked", "closest", "popular"] | None = None


class AddToCartRequest(BaseModel):
    """A dish and how many."""

    dish_id: str
    quantity: int = 1


class UpdateCartRequest(BaseModel):
    """The new quantity for a dish in the cart. 0 removes it."""

    quantity: int


class OrderLine(BaseModel):
    """One dish in a cart or an order."""

    dish_id: str
    name: str
    quantity: int
    price: int
    line_total: int


class CartResponse(BaseModel):
    """The user's cart."""

    restaurant_id: str | None = None
    restaurant_name: str | None = None
    open_now: bool | None = None
    items: list[OrderLine] = []
    subtotal: int = 0
    eta_minutes: int | None = None
    warnings: list[str] = []


class PreviewResponse(BaseModel):
    """What the user must see before saying yes, and the id that proves they saw it."""

    confirmation_id: str
    expires_at: datetime
    restaurant_name: str
    items: list[OrderLine]
    subtotal: int
    total: int
    eta_minutes: int
    deliver_to: str
    warnings: list[str]
    requires_second_confirmation: bool
    over_default_budget: bool
    confirm_prompt: str


class PlaceOrderRequest(BaseModel):
    """The confirmation id from a preview. The second yes only counts after the server has asked for it."""

    confirmation_id: str
    high_value_confirmed: bool = False


class TimelineStep(BaseModel):
    """A status the order has reached, and when."""

    status: str
    at: datetime


class OrderResponse(BaseModel):
    """An order as its owner sees it."""

    id: UUID
    status: str
    restaurant_name: str
    items: list[OrderLine]
    total: int
    deliver_to: str
    placed_at: datetime
    eta_minutes: int
    eta_remaining_minutes: int
    timeline: list[TimelineStep]


class SearchToolResult(ToolResult, SearchResponse):
    """Result of search_restaurants."""


class CartToolResult(ToolResult):
    """Result of every cart tool."""

    cart: CartResponse | None = None


class PreviewToolResult(ToolResult):
    """Result of preview_order. The preview fields are missing when it was refused."""

    confirmation_id: str | None = None
    preview: PreviewResponse | None = None


class OrderToolResult(ToolResult):
    """Result of place_order, track_order and cancel_order."""

    order: OrderResponse | None = None


class UsualDish(DishSummary):
    """A dish this user has ordered before."""

    times_ordered: int


class ProfileToolResult(ToolResult):
    """Result of get_profile."""

    profile: ProfileResponse | None = None
    # What the user orders most, so an assistant can offer "your usual".
    usual_dishes: list[UsualDish] = []


class VoiceTurn(BaseModel):
    """Sent with every message while the voice agent is open. Genie then also answers aloud."""

    last_language: Literal["en", "hi"] = "en"
    spoken_language: Literal["en", "hi", "hinglish"] | None = Field(default=None, description="What the last recording was in")
    original_words: str | None = Field(default=None, max_length=1000, description="The recording in the user's own language")


# The page finds out the weather. Only these words are accepted, so nothing else can reach the model this way.
Weather = Literal["rainy", "hot", "cool", "pleasant"]


class ChatRequest(BaseModel):
    """A message for Genie. The page makes up a thread id for each new chat."""

    thread_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    message: str = Field(min_length=1, max_length=500)
    voice: VoiceTurn | None = None
    weather: Weather | None = None
    # New for every message. Sending the same id again returns the same answer, so a lost connection can be repaired.
    turn_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{1,64}$")


class VoiceResponse(BaseModel):
    """What the user said."""

    text: str
    language: Literal["en", "hi", "hinglish"] | None = None
    # The user's own words, if the text above is a translation of them.
    shown_as: str | None = None
    # Everything that was said, in the user's own language. It goes back to Genie with the message.
    original: str | None = None
