"""Discount code endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_discount_code_service
from app.schemas.discount_code import DiscountCodeCreate, DiscountCodeRead
from app.services.discount_code_service import DiscountCodeService

router = APIRouter(prefix="/discount-codes", tags=["discount-codes"])
Service = Annotated[DiscountCodeService, Depends(get_discount_code_service)]


@router.post("", response_model=DiscountCodeRead, status_code=status.HTTP_201_CREATED)
def create_discount_code(payload: DiscountCodeCreate, service: Service) -> DiscountCodeRead:
    """Create a percentage discount code."""
    return DiscountCodeRead.model_validate(service.create(payload))
