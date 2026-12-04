"""Customer operations."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate


class CustomerService:
    """Registers and looks up customers."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.customers = CustomerRepository(session)

    def register(self, payload: CustomerCreate) -> Customer:
        """Register a customer. Emails are unique regardless of case."""
        email = payload.email.strip().lower()
        if self.customers.get_by_email(email) is not None:
            raise ConflictError(f"A customer with email {email} already exists")
        customer = self.customers.add(Customer(email=email, full_name=payload.full_name.strip()))
        self.session.commit()
        return customer

    def get(self, customer_id: int) -> Customer:
        """Return a customer or raise NotFoundError."""
        customer = self.customers.get(customer_id)
        if customer is None:
            raise NotFoundError(f"Customer {customer_id} not found")
        return customer

    def list(self, *, limit: int, offset: int) -> list[Customer]:
        """Return one page of customers."""
        return self.customers.list(limit=limit, offset=offset)
