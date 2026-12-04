"""Customer data access."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.customer import Customer


class CustomerRepository:
    """Queries and persistence for customers."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, customer_id: int) -> Customer | None:
        """Return a customer by ID, or None."""
        return self.session.get(Customer, customer_id)

    def get_by_email(self, email: str) -> Customer | None:
        """Return a customer by email (case-insensitive), or None."""
        return self.session.scalar(select(Customer).where(func.lower(Customer.email) == email.lower()))

    def list(self, *, limit: int, offset: int) -> list[Customer]:
        """Return one page of customers ordered by ID."""
        query = select(Customer).order_by(Customer.id).limit(limit).offset(offset)
        return list(self.session.scalars(query).all())

    def add(self, customer: Customer) -> Customer:
        """Stage a new customer and assign its ID."""
        self.session.add(customer)
        self.session.flush()
        return customer
