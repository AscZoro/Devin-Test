"""Order schemas."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus


class OrderItemCreate(BaseModel):
    """A product and quantity requested in a new order."""

    product_id: int = Field(gt=0)
    quantity: int = Field(ge=1, le=1000)


class OrderCreate(BaseModel):
    """Payload for placing an order."""

    customer_id: int = Field(gt=0)
    items: list[OrderItemCreate] = Field(min_length=1, max_length=50)
    discount_code: str | None = Field(default=None, min_length=1, max_length=50)


class OrderStatusUpdate(BaseModel):
    """Payload for moving an order to a new status."""

    status: OrderStatus


class OrderItemRead(BaseModel):
    """An order line as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class OrderRead(BaseModel):
    """An order as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    status: OrderStatus
    subtotal: Decimal
    discount_amount: Decimal
    tax: Decimal
    total: Decimal
    items: list[OrderItemRead]
    created_at: datetime
    updated_at: datetime


class OrderPage(BaseModel):
    """A page of orders."""

    items: list[OrderRead]
    total: int
    limit: int
    offset: int
