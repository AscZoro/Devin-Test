"""Discount code operations."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.errors import ConflictError
from app.models.discount_code import DiscountCode
from app.repositories.discount_code_repository import DiscountCodeRepository
from app.schemas.discount_code import DiscountCodeCreate


class DiscountCodeService:
    """Creates discount codes."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.codes = DiscountCodeRepository(session)

    def create(self, payload: DiscountCodeCreate) -> DiscountCode:
        """Add a discount code. Codes must be unique, ignoring case."""
        if self.codes.get_by_code(payload.code) is not None:
            raise ConflictError(f"A discount code {payload.code} already exists")
        code = self.codes.add(DiscountCode(**payload.model_dump()))
        self.session.commit()
        return code
