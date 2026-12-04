"""Stock movement data access."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import StockMovement


class StockMovementRepository:
    """Queries and persistence for the stock movement ledger."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, movement: StockMovement) -> StockMovement:
        """Stage a new movement record."""
        self.session.add(movement)
        return movement

    def list_for_product(self, product_id: int, *, limit: int) -> list[StockMovement]:
        """Return the most recent movements for a product, newest first."""
        query = (
            select(StockMovement)
            .where(StockMovement.product_id == product_id)
            .order_by(StockMovement.id.desc())
            .limit(limit)
        )
        return list(self.session.scalars(query).all())
