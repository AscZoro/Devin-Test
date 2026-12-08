"""FastAPI dependency providers."""

from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database import get_session
from app.services.customer_service import CustomerService
from app.services.discount_code_service import DiscountCodeService
from app.services.inventory_service import InventoryService
from app.services.order_service import OrderService
from app.services.product_service import ProductService

DbSession = Annotated[Session, Depends(get_session)]
AppSettings = Annotated[Settings, Depends(get_settings)]


class Pagination:
    """Validated limit/offset query parameters."""

    def __init__(
        self,
        limit: Annotated[int | None, Query(ge=1)] = None,
        offset: Annotated[int, Query(ge=0)] = 0,
        settings: Settings = Depends(get_settings),
    ) -> None:
        requested = limit if limit is not None else settings.default_page_size
        self.limit = min(requested, settings.max_page_size)
        self.offset = offset


def get_product_service(session: DbSession) -> ProductService:
    """Provide a ProductService bound to the request session."""
    return ProductService(session)


def get_inventory_service(session: DbSession) -> InventoryService:
    """Provide an InventoryService bound to the request session."""
    return InventoryService(session)


def get_customer_service(session: DbSession) -> CustomerService:
    """Provide a CustomerService bound to the request session."""
    return CustomerService(session)


def get_discount_code_service(session: DbSession) -> DiscountCodeService:
    """Provide a DiscountCodeService bound to the request session."""
    return DiscountCodeService(session)


def get_order_service(session: DbSession, settings: AppSettings) -> OrderService:
    """Provide an OrderService bound to the request session."""
    return OrderService(session, settings)
