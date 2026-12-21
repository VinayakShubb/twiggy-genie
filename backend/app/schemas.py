"""Request and response shapes shared by the REST API and the MCP server."""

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


Diet = Literal["veg", "eggetarian", "jain", "nonveg"]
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


class ToolError(BaseModel):
    """Why a tool refused, in a sentence the assistant can show the user."""

    code: str
    message: str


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
