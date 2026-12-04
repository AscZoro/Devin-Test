"""Domain exceptions and their mapping to HTTP responses."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class DomainError(Exception):
    """Base class for business-rule errors raised by services."""

    status_code = 400
    code = "domain_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(DomainError):
    """A requested resource does not exist."""

    status_code = 404
    code = "not_found"


class ConflictError(DomainError):
    """The request conflicts with the current state of a resource."""

    status_code = 409
    code = "conflict"


class InsufficientStockError(ConflictError):
    """There is not enough stock to fulfil the request."""

    code = "insufficient_stock"


class InvalidStateError(ConflictError):
    """The resource cannot move to the requested state."""

    code = "invalid_state"


class BusinessRuleError(DomainError):
    """The request breaks a business rule."""

    status_code = 422
    code = "business_rule_violation"


def register_exception_handlers(app: FastAPI) -> None:
    """Return domain errors as JSON with a stable error code."""

    @app.exception_handler(DomainError)
    async def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )
