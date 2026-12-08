"""Discount code schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DiscountCodeCreate(BaseModel):
    """Payload for creating a discount code."""

    code: str = Field(min_length=1, max_length=50)
    percent_off: int = Field(ge=1, le=50)
    active: bool = True

    @field_validator("code")
    @classmethod
    def strip_code(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank codes."""
        value = value.strip()
        if not value:
            raise ValueError("code must not be blank")
        return value


class DiscountCodeRead(BaseModel):
    """A discount code as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    percent_off: int
    active: bool
    created_at: datetime
