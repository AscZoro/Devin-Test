"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import customers, discount_codes, health, inventory, orders, products
from app.database import init_db
from app.errors import register_exception_handlers


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Create database tables on startup."""
    init_db()
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application with all routers registered."""
    app = FastAPI(title="Order & Inventory Service", version="1.4.0", lifespan=lifespan)
    register_exception_handlers(app)
    for module in (health, products, inventory, customers, orders, discount_codes):
        app.include_router(module.router)
    return app


app = create_app()
