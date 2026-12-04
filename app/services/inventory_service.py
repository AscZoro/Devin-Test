"""Stock level operations and the movement ledger."""

from sqlalchemy.orm import Session

from app.errors import BusinessRuleError, NotFoundError
from app.models.inventory import MovementReason, StockMovement
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.repositories.stock_movement_repository import StockMovementRepository


class InventoryService:
    """Changes stock levels and records every change in the ledger."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.products = ProductRepository(session)
        self.movements = StockMovementRepository(session)

    def adjust_stock(
        self, product_id: int, change: int, reason: MovementReason, reference: str | None = None
    ) -> Product:
        """Apply a manual stock change. Stock can never go below zero."""
        product = self.products.get(product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")

        new_quantity = product.stock_quantity + change
        if new_quantity < 0:
            raise BusinessRuleError(
                f"Adjustment of {change} would leave product {product_id} with negative stock"
            )

        product.stock_quantity = new_quantity
        self.movements.add(
            StockMovement(product_id=product.id, change=change, reason=reason, reference=reference)
        )
        self.session.commit()
        self.session.refresh(product)
        return product

    def record_sale(self, product: Product, quantity: int, order_id: int) -> None:
        """Reduce stock for a sold quantity. The caller commits the transaction."""
        product.stock_quantity -= quantity
        self.movements.add(
            StockMovement(
                product_id=product.id,
                change=-quantity,
                reason=MovementReason.SALE,
                reference=f"order:{order_id}",
            )
        )

    def low_stock(self, threshold: int) -> list[Product]:
        """Return active products at or below the stock threshold."""
        return self.products.list_low_stock(threshold)

    def movement_history(self, product_id: int, limit: int) -> list[StockMovement]:
        """Return recent stock movements for a product."""
        if self.products.get(product_id) is None:
            raise NotFoundError(f"Product {product_id} not found")
        return self.movements.list_for_product(product_id, limit=limit)
