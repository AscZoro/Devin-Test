"""Product data access."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    """Queries and persistence for products."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, product_id: int) -> Product | None:
        """Return a product by ID, or None."""
        return self.session.get(Product, product_id)

    def get_by_sku(self, sku: str) -> Product | None:
        """Return a product by SKU, or None."""
        return self.session.scalar(select(Product).where(Product.sku == sku))

    def list(
        self,
        *,
        category: str | None = None,
        active_only: bool = True,
        limit: int,
        offset: int,
    ) -> tuple[list[Product], int]:
        """Return one page of products ordered by ID, plus the total match count."""
        query = select(Product)
        if category is not None:
            query = query.where(Product.category == category)
        if active_only:
            query = query.where(Product.is_active.is_(True))

        total = self.session.scalar(select(func.count()).select_from(query.subquery())) or 0
        rows = self.session.scalars(query.order_by(Product.id).limit(limit).offset(offset)).all()
        return list(rows), total

    def list_low_stock(self, threshold: int) -> list[Product]:
        """Return active products whose stock is at or below ``threshold``, lowest first."""
        query = (
            select(Product)
            .where(Product.is_active.is_(True), Product.stock_quantity < threshold)
            .order_by(Product.stock_quantity, Product.id)
        )
        return list(self.session.scalars(query).all())

    def add(self, product: Product) -> Product:
        """Stage a new product and assign its ID."""
        self.session.add(product)
        self.session.flush()
        return product
