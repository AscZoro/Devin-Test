"""Order endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import Pagination, get_order_service
from app.models.order import OrderStatus
from app.schemas.order import OrderCreate, OrderPage, OrderRead, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])
Service = Annotated[OrderService, Depends(get_order_service)]


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def place_order(payload: OrderCreate, service: Service) -> OrderRead:
    """Place an order and reserve its stock."""
    return OrderRead.model_validate(service.place_order(payload))


@router.get("", response_model=OrderPage)
def list_orders(
    service: Service,
    page: Annotated[Pagination, Depends()],
    customer_id: int | None = None,
    status_filter: Annotated[OrderStatus | None, Query(alias="status")] = None,
) -> OrderPage:
    """List orders, newest first, optionally filtered by customer or status."""
    items, total = service.list(
        customer_id=customer_id, status=status_filter, limit=page.limit, offset=page.offset
    )
    return OrderPage(
        items=[OrderRead.model_validate(o) for o in items],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, service: Service) -> OrderRead:
    """Return a single order with its lines."""
    return OrderRead.model_validate(service.get(order_id))


@router.patch("/{order_id}/status", response_model=OrderRead)
def change_order_status(order_id: int, payload: OrderStatusUpdate, service: Service) -> OrderRead:
    """Move an order to its next status."""
    return OrderRead.model_validate(service.change_status(order_id, payload.status))
