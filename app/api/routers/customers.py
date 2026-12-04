"""Customer endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import Pagination, get_customer_service
from app.schemas.customer import CustomerCreate, CustomerRead
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])
Service = Annotated[CustomerService, Depends(get_customer_service)]


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def register_customer(payload: CustomerCreate, service: Service) -> CustomerRead:
    """Register a new customer."""
    return CustomerRead.model_validate(service.register(payload))


@router.get("", response_model=list[CustomerRead])
def list_customers(service: Service, page: Annotated[Pagination, Depends()]) -> list[CustomerRead]:
    """List customers."""
    return [CustomerRead.model_validate(c) for c in service.list(limit=page.limit, offset=page.offset)]


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int, service: Service) -> CustomerRead:
    """Return a single customer."""
    return CustomerRead.model_validate(service.get(customer_id))
