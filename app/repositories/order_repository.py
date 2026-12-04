"""Order data access."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.order import Order


class OrderRepository:
    """Queries and persistence for orders."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, order_id: int) -> Order | None:
        """Return an order with its items, or None."""
        return self.session.get(Order, order_id)

    def list(
        self,
        *,
        customer_id: int | None = None,
        status: str | None = None,
        limit: int,
        offset: int,
    ) -> tuple[list[Order], int]:
        """Return one page of orders, newest first, plus the total match count."""
        query = select(Order)
        if customer_id is not None:
            query = query.where(Order.customer_id == customer_id)
        if status is not None:
            query = query.where(Order.status == status)

        total = self.session.scalar(select(func.count()).select_from(query.subquery())) or 0
        rows = self.session.scalars(query.order_by(Order.id.desc()).limit(limit).offset(offset)).all()
        return list(rows), total

    def add(self, order: Order) -> Order:
        """Stage a new order and assign its ID."""
        self.session.add(order)
        self.session.flush()
        return order
