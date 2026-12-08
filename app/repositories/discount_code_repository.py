"""Discount code data access."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.discount_code import DiscountCode


class DiscountCodeRepository:
    """Queries and persistence for discount codes."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_code(self, code: str) -> DiscountCode | None:
        """Return a discount code by its code, matched case-insensitively, or None."""
        return self.session.scalar(
            select(DiscountCode).where(func.lower(DiscountCode.code) == code.lower())
        )

    def add(self, discount_code: DiscountCode) -> DiscountCode:
        """Stage a new discount code and assign its ID."""
        self.session.add(discount_code)
        self.session.flush()
        return discount_code
