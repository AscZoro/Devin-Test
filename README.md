# Order & Inventory Service

REST API for managing a product catalogue, stock levels, customers and orders.

## Tech stack

- Python 3.11+
- FastAPI
- SQLAlchemy 2 (SQLite by default)
- Pydantic 2
- pytest

## Getting started

```powershell
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

The interactive API docs are at http://127.0.0.1:8000/docs.

## Running tests

```powershell
python -m pytest
```

Tests use an in-memory SQLite database, so they don't touch local data.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./order_inventory.db` | Database connection string |
| `TAX_RATE` | `0.10` | Sales tax applied to order subtotals |
| `LOW_STOCK_THRESHOLD` | `10` | Default threshold for the low-stock report |
| `DEFAULT_PAGE_SIZE` | `20` | Page size when `limit` is not given |
| `MAX_PAGE_SIZE` | `100` | Largest allowed `limit` |

## API overview

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Service health |
| POST | `/products` | Create a product |
| GET | `/products` | List products (`category`, `include_inactive`, `limit`, `offset`) |
| GET | `/products/{id}` | Get a product |
| PATCH | `/products/{id}` | Update name, category, price or active flag |
| POST | `/inventory/{product_id}/adjustments` | Restock or correct stock |
| GET | `/inventory/{product_id}/movements` | Stock movement history |
| GET | `/inventory/low-stock` | Products at or below the stock threshold |
| POST | `/customers` | Register a customer |
| GET | `/customers` | List customers |
| GET | `/customers/{id}` | Get a customer |
| POST | `/orders` | Place an order |
| GET | `/orders` | List orders (`customer_id`, `status`, `limit`, `offset`) |
| GET | `/orders/{id}` | Get an order |
| PATCH | `/orders/{id}/status` | Move an order to its next status |

Order status flow: `PENDING` → `PAID` → `SHIPPED`.

## Architecture

```
app/
├── api/
│   ├── dependencies.py    request-scoped services, pagination
│   └── routers/           HTTP endpoints, one module per resource
├── services/              business rules and transactions
├── repositories/          database queries
├── models/                SQLAlchemy ORM models
├── schemas/               Pydantic request and response models
├── config.py              settings from environment variables
├── database.py            engine, session, declarative base
├── errors.py              domain exceptions and HTTP mapping
└── main.py                application factory
tests/
├── api/                   endpoint tests
└── unit/                  service and calculation tests
```

Requests flow `router → service → repository → model`. Routers stay thin, services own
business rules and commit transactions, and repositories only query and stage data.

Errors raised by services are subclasses of `DomainError` and are returned as:

```json
{"error": {"code": "insufficient_stock", "message": "Only 2 units of MUG-001 in stock"}}
```
