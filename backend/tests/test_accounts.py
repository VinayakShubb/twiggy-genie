"""Checks signup, login, profiles and the judges' test token."""

import time
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import jwt
import pytest

from app.api.eval import MAX_CALLS_PER_MINUTE, recent_calls
from app.auth import create_token as sign_token
from app.config import get_settings
from tests.conftest import CreateToken, build_auth_header

pytestmark = pytest.mark.anyio

TEST_PASSWORD = "a-test-password"
PROFILE = {
    "city": "Pune",
    "address_text": "12 MG Road",
    "diet": "jain",
    "allergens": ["gluten"],
    "default_budget": 400,
}


async def sign_up(client: httpx.AsyncClient, email: str) -> httpx.Response:
    """Open an account with the shared test password."""
    body = {"email": email, "password": TEST_PASSWORD, "name": "Asha"}
    return await client.post("/api/auth/signup", json=body)


async def test_health(client: httpx.AsyncClient) -> None:
    response = await client.get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


async def test_signup_then_login(client: httpx.AsyncClient) -> None:
    signup = await sign_up(client, "Asha@Example.com")
    assert signup.status_code == 201
    assert "password" not in signup.text

    login = await client.post("/api/auth/login", json={"email": "asha@example.com", "password": TEST_PASSWORD})
    assert login.status_code == 200
    me = await client.get("/api/me", headers=build_auth_header(login.json()["token"]))
    assert me.json()["user"]["email"] == "asha@example.com"
    assert me.json()["profile"] is None


async def test_same_email_cannot_sign_up_twice(client: httpx.AsyncClient) -> None:
    await sign_up(client, "twice@example.com")
    response = await sign_up(client, "TWICE@example.com")
    assert (response.status_code, response.json()["error"]["code"]) == (409, "EMAIL_TAKEN")


async def test_wrong_password_and_unknown_email_look_the_same(client: httpx.AsyncClient) -> None:
    await sign_up(client, "real@example.com")
    wrong_password = await client.post("/api/auth/login", json={"email": "real@example.com", "password": "wrong"})
    unknown_email = await client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrong"})
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


async def test_validation_error_never_repeats_the_password(client: httpx.AsyncClient) -> None:
    body = {"email": "short@example.com", "password": "secret7", "name": "Asha"}
    response = await client.post("/api/auth/signup", json=body)
    assert response.status_code == 422
    assert "secret7" not in response.text


async def test_profile_belongs_to_one_user(client: httpx.AsyncClient) -> None:
    first = build_auth_header((await sign_up(client, "first@example.com")).json()["token"])
    second = build_auth_header((await sign_up(client, "second@example.com")).json()["token"])
    saved = await client.put("/api/me/profile", json=PROFILE, headers=first)
    assert saved.status_code == 200
    # No coordinates were sent, so the city centre of Pune is used.
    assert (saved.json()["lat"], saved.json()["lng"]) == (18.51159, 73.87447)
    assert (await client.get("/api/me", headers=second)).json()["profile"] is None


async def test_eval_token_creates_a_fresh_user_with_the_profile(
    client: httpx.AsyncClient, create_token: CreateToken
) -> None:
    first_token = await create_token("eggetarian", ["peanut", "soy"], "Chennai")
    second_token = await create_token("eggetarian", ["peanut", "soy"], "Chennai")
    first = (await client.get("/api/me", headers=build_auth_header(first_token))).json()
    second = (await client.get("/api/me", headers=build_auth_header(second_token))).json()
    assert first["user"]["id"] != second["user"]["id"]
    assert first["profile"]["diet"] == "eggetarian"
    assert first["profile"]["allergens"] == ["peanut", "soy"]
    assert first["profile"]["address_text"] == "City centre, Chennai"


async def test_eval_token_works_without_a_budget(client: httpx.AsyncClient) -> None:
    response = await client.post("/api/eval/token", json={"diet": "veg", "allergens": [], "city": "Delhi"})
    assert list(response.json()) == ["token"]
    me = await client.get("/api/me", headers=build_auth_header(response.json()["token"]))
    assert me.json()["profile"]["default_budget"] == 500


async def test_eval_token_accepts_other_allergen_spellings(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    token = await create_token("veg", ["Peanuts", "tree nuts"])
    me = await client.get("/api/me", headers=build_auth_header(token))
    assert me.json()["profile"]["allergens"] == ["peanut", "tree_nut"]


@pytest.mark.parametrize(("written", "meant"), [("Veg", "veg"), ("non-veg", "nonveg"), ("Vegetarian", "veg")])
async def test_eval_token_accepts_other_diet_spellings(
    client: httpx.AsyncClient, create_token: CreateToken, written: str, meant: str
) -> None:
    me = await client.get("/api/me", headers=build_auth_header(await create_token(written)))
    assert me.json()["profile"]["diet"] == meant


@pytest.mark.parametrize("wrong_field", [{"diet": "vegan"}, {"allergens": ["sesame"]}, {"city": "Kolkata"}])
async def test_eval_token_refuses_unknown_values(client: httpx.AsyncClient, wrong_field: dict) -> None:
    body = {"diet": "veg", "allergens": [], "city": "Delhi", "budget": 500, **wrong_field}
    response = await client.post("/api/eval/token", json=body)
    assert response.status_code == 422
    assert next(iter(wrong_field)) in response.json()["error"]["message"]


async def test_eval_token_is_rate_limited(client: httpx.AsyncClient) -> None:
    body = {"diet": "wrong"}
    recent_calls.clear()
    responses = [await client.post("/api/eval/token", json=body) for _ in range(MAX_CALLS_PER_MINUTE + 1)]
    recent_calls.clear()
    assert responses[-2].status_code == 422
    assert responses[-1].status_code == 429


async def test_each_demo_login_gets_its_own_ready_account(client: httpx.AsyncClient) -> None:
    first = await client.post("/api/auth/demo")
    second = await client.post("/api/auth/demo")
    assert first.status_code == second.status_code == 201
    assert first.json()["user"]["id"] != second.json()["user"]["id"]
    me = (await client.get("/api/me", headers=build_auth_header(first.json()["token"]))).json()
    assert (me["profile"]["diet"], me["profile"]["allergens"]) == ("veg", ["peanut"])


async def test_demo_login_is_rate_limited(client: httpx.AsyncClient) -> None:
    recent_calls["127.0.0.1"].extend([time.monotonic()] * MAX_CALLS_PER_MINUTE)
    assert (await client.post("/api/auth/demo")).status_code == 429


async def test_bad_tokens_are_refused(client: httpx.AsyncClient) -> None:
    secret = get_settings().jwt_secret
    an_hour_ago = datetime.now(UTC) - timedelta(hours=1)
    bad_tokens = [
        "not-a-token",
        jwt.encode({"sub": str(uuid4()), "exp": an_hour_ago}, secret, algorithm="HS256"),
        jwt.encode({"sub": str(uuid4()), "exp": 9999999999}, "x" * 32, algorithm="HS256"),
        sign_token(uuid4()),  # signed by us, but the user does not exist
    ]
    for token in bad_tokens:
        assert (await client.get("/api/me", headers=build_auth_header(token))).status_code == 401
    assert (await client.get("/api/me")).status_code == 401
