"""Errors that a user or judge can understand, all returned in one shape."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas import DishSummary


class TwiggyError(Exception):
    """A rule was broken. Services raise it, and REST and MCP each turn it into a reply."""

    def __init__(
        self, code: str, message: str, status_code: int = 400, alternatives: list[DishSummary] | None = None
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.alternatives = alternatives or []


def build_error_response(
    status_code: int, code: str, message: str, alternatives: list[DishSummary] | None = None
) -> JSONResponse:
    """The single error shape used by every REST route."""
    dishes = [dish.model_dump() for dish in alternatives or []]
    content = {"error": {"code": code, "message": message, "alternatives": dishes}}
    return JSONResponse(status_code=status_code, content=content)


async def handle_twiggy_error(request: Request, error: TwiggyError) -> JSONResponse:
    """Send one of our own errors to the client."""
    return build_error_response(error.status_code, error.code, error.message, error.alternatives)


async def handle_validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    """Say which field is wrong. The sent value is left out because it could be a password."""
    first_problem = error.errors()[0]
    field = ".".join(str(part) for part in first_problem["loc"] if part != "body") or "request body"
    reason = first_problem["msg"].removeprefix("Value error, ")
    return build_error_response(422, "INVALID_REQUEST", f"{field}: {reason}")


def register_error_handlers(app: FastAPI) -> None:
    """Connect the handlers above to the app."""
    app.add_exception_handler(TwiggyError, handle_twiggy_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
