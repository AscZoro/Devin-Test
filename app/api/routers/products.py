"""Product catalogue endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import Pagination, get_product_service
from app.schemas.product import ProductCreate, ProductPage, ProductRead, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])
Service = Annotated[ProductService, Depends(get_product_service)]


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, service: Service) -> ProductRead:
    """Add a product to the catalogue."""
    return ProductRead.model_validate(service.create(payload))


@router.get("", response_model=ProductPage)
def list_products(
    service: Service,
    page: Annotated[Pagination, Depends()],
    category: str | None = None,
    include_inactive: Annotated[bool, Query()] = False,
) -> ProductPage:
    """List products, optionally filtered by category."""
    items, total = service.list(
        category=category, include_inactive=include_inactive, limit=page.limit, offset=page.offset
    )
    return ProductPage(
        items=[ProductRead.model_validate(p) for p in items],
        total=total,
        limit=page.limit,
        offset=page.offset,
    )


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, service: Service) -> ProductRead:
    """Return a single product."""
    return ProductRead.model_validate(service.get(product_id))


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(product_id: int, payload: ProductUpdate, service: Service) -> ProductRead:
    """Update product details."""
    return ProductRead.model_validate(service.update(product_id, payload))
