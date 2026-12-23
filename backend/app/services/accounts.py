"""Creating users, logging in and saving profiles."""

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.auth import hash_password, is_correct_password
from app.errors import TwiggyError
from app.models import Profile, User
from app.schemas import DEFAULT_BUDGET, EvalTokenRequest, LoginRequest, ProfileRequest, SignupRequest
from app.services.locations import CITY_CENTRES, get_city_centre_address

# The peanut allergy lets a visitor see the food safety rules at work straight away.
DEMO_PROFILE = EvalTokenRequest(diet="veg", allergens=["peanut"], city="Bengaluru", budget=DEFAULT_BUDGET)


async def sign_up(session: AsyncSession, request: SignupRequest) -> User:
    """Create an account, or explain that the email is already used."""
    # Hashing is slow on purpose, so it runs in a thread and other requests don't wait.
    password_hash = await run_in_threadpool(hash_password, request.password)
    user = User(email=request.email, name=request.name, password_hash=password_hash)
    session.add(user)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise TwiggyError("EMAIL_TAKEN", "An account with this email already exists. Try logging in.", 409) from error
    return user


async def log_in(session: AsyncSession, request: LoginRequest) -> User:
    """Return the user if the email and password match."""
    user = await session.scalar(select(User).where(User.email == request.email))
    is_valid = (
        user is not None
        and user.password_hash is not None
        and await run_in_threadpool(is_correct_password, request.password, user.password_hash)
    )
    if user is None or not is_valid:
        # One message for both cases, so nobody can find out which emails have accounts.
        raise TwiggyError("WRONG_LOGIN", "Email or password is incorrect.", 401)
    return user


async def save_profile(session: AsyncSession, user: User, request: ProfileRequest) -> Profile:
    """Create or replace the user's profile. This is the only place an address or diet can change."""
    profile = await session.get(Profile, user.id)
    if profile is None:
        profile = Profile(user_id=user.id)
        session.add(profile)

    city_centre = CITY_CENTRES[request.city]
    profile.city = request.city
    profile.address_text = request.address_text
    profile.lat = city_centre.lat if request.lat is None else request.lat
    profile.lng = city_centre.lng if request.lng is None else request.lng
    profile.diet = request.diet
    profile.allergens = sorted(set(request.allergens))
    profile.default_budget = request.default_budget
    profile.language_pref = request.language_pref
    await session.commit()
    return profile


async def create_eval_user(session: AsyncSession, request: EvalTokenRequest, name: str = "Test user") -> User:
    """Create a fresh test user. The address is the city centre because the tests only send a city."""
    user = User(id=uuid4(), email=f"eval-{uuid4()}@twiggy.invalid", name=name, is_eval=True)
    session.add(user)
    # Send the user row first, because the profile points to it.
    await session.flush()
    profile_request = ProfileRequest(
        city=request.city,
        address_text=get_city_centre_address(request.city),
        diet=request.diet,
        allergens=request.allergens,
        default_budget=request.budget or DEFAULT_BUDGET,
    )
    await save_profile(session, user, profile_request)
    return user


async def create_demo_user(session: AsyncSession) -> User:
    """Create a demo user for one visitor, so two visitors never share a cart, orders or chats."""
    return await create_eval_user(session, DEMO_PROFILE, name="Demo")
