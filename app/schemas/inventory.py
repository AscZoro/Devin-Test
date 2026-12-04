"""Inventory schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StockAdjustmentCreate(BaseModel):
    """A manual change to a product's stock level."""

    change: int = Field(ge=-100_000, le=100_000)
    reason: Literal["RESTOCK", "ADJUSTMENT"]
    reference: str | None = Field(default=None, max_length=100)

    @field_validator("change")
    @classmethod
    def change_not_zero(cls, value: int) -> int:
        """Reject adjustments that would not change stock."""
        if value == 0:
            raise ValueError("change must not be zero")
        return value


class StockMovementRead(BaseModel):
    """A stock movement as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    change: int
    reason: str
    reference: str | None
    created_at: datetime
