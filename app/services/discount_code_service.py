"""Discount code operations."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.errors import ConflictError
from app.models.discount import DiscountCode
from app.repositories.discount_code_repository import DiscountCodeRepository
from app.schemas.discount import DiscountCodeCreate


class DiscountCodeService:
    """Creates discount codes."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.codes = DiscountCodeRepository(session)

    def create(self, payload: DiscountCodeCreate) -> DiscountCode:
        """Add a discount code. Codes are unique case-insensitively."""
        code_key = payload.code.upper()
        if self.codes.get_by_code_key(code_key) is not None:
            raise ConflictError(f"A discount code {payload.code} already exists")
        code = self.codes.add(
            DiscountCode(
                code=payload.code,
                code_key=code_key,
                percent_off=payload.percent_off,
                active=payload.active,
            )
        )
        self.session.commit()
        self.session.refresh(code)
        return code
