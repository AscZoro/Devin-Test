# Order & Inventory Service

## Commands
- Install: `python -m pip install -r requirements-dev.txt`
- Test: `python -m pytest` (single file: `python -m pytest tests/api/test_orders_api.py`)
- Run: `python -m uvicorn app.main:app --reload`

## Architecture
- Layers: `api/routers` -> `services` -> `repositories` -> `models`. Never skip a layer.
- Routers: HTTP only. No business rules, no direct queries.
- Services: business rules; the only layer that commits transactions.
- Repositories: queries and staging only; never commit.
- Raise `DomainError` subclasses from `app/errors.py`; never raise `HTTPException` in services.

## Conventions
- Money is `Decimal`, rounded to cents with `to_money()` in `app/services/pricing_service.py`.
- Every stock change goes through `InventoryService` so it is recorded as a `StockMovement`.
- New endpoints need API tests in `tests/api/`; new calculations need unit tests in `tests/unit/`.
- Type hints and a one-line docstring on public functions.
