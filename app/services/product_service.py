"""Product catalogue operations."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    """Creates, reads and updates products."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.products = ProductRepository(session)

    def create(self, payload: ProductCreate) -> Product:
        """Add a product. SKUs must be unique."""
        if self.products.get_by_sku(payload.sku) is not None:
            raise ConflictError(f"A product with SKU {payload.sku} already exists")
        product = self.products.add(Product(**payload.model_dump()))
        self.session.commit()
        return product

    def get(self, product_id: int) -> Product:
        """Return a product or raise NotFoundError."""
        product = self.products.get(product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")
        return product

    def list(
        self, *, category: str | None, include_inactive: bool, limit: int, offset: int
    ) -> tuple[list[Product], int]:
        """Return one page of products and the total match count."""
        return self.products.list(
            category=category, active_only=not include_inactive, limit=limit, offset=offset
        )

    def update(self, product_id: int, payload: ProductUpdate) -> Product:
        """Apply the fields present in ``payload`` to a product."""
        product = self.get(product_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        self.session.commit()
        self.session.refresh(product)
        return product
