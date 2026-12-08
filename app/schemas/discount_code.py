"""Discount code schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DiscountCodeCreate(BaseModel):
    """Payload for creating a discount code."""

    code: str = Field(min_length=1, max_length=64)
    percent_off: int = Field(ge=1, le=50)
    active: bool = True


class DiscountCodeRead(BaseModel):
    """A discount code as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    percent_off: int
    active: bool
    created_at: datetime
    updated_at: datetime
