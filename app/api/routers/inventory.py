"""Inventory endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import AppSettings, get_inventory_service
from app.models.inventory import MovementReason
from app.schemas.inventory import StockAdjustmentCreate, StockMovementRead
from app.schemas.product import ProductRead
from app.services.inventory_service import InventoryService

router = APIRouter(prefix="/inventory", tags=["inventory"])
Service = Annotated[InventoryService, Depends(get_inventory_service)]


@router.get("/low-stock", response_model=list[ProductRead])
def low_stock(
    service: Service,
    settings: AppSettings,
    threshold: Annotated[int | None, Query(ge=0)] = None,
) -> list[ProductRead]:
    """List active products at or below the low-stock threshold."""
    limit = threshold if threshold is not None else settings.low_stock_threshold
    return [ProductRead.model_validate(p) for p in service.low_stock(limit)]


@router.post("/{product_id}/adjustments", response_model=ProductRead)
def adjust_stock(product_id: int, payload: StockAdjustmentCreate, service: Service) -> ProductRead:
    """Restock or correct a product's stock level."""
    product = service.adjust_stock(
        product_id, payload.change, MovementReason(payload.reason), payload.reference
    )
    return ProductRead.model_validate(product)


@router.get("/{product_id}/movements", response_model=list[StockMovementRead])
def list_movements(
    product_id: int,
    service: Service,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[StockMovementRead]:
    """Return recent stock movements for a product, newest first."""
    return [StockMovementRead.model_validate(m) for m in service.movement_history(product_id, limit)]
