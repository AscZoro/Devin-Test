"""Shared fixtures: an isolated in-memory database and an API client per test."""

from collections.abc import Callable, Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  (registers models with the metadata)
from app.database import Base, get_session
from app.main import create_app


@pytest.fixture
def engine() -> Iterator[Engine]:
    """Provide a fresh in-memory SQLite database."""
    test_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    """Provide a session factory bound to the test database."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def db_session(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    """Provide a session for service-level tests."""
    with session_factory() as session:
        yield session


@pytest.fixture
def client(session_factory: sessionmaker[Session]) -> TestClient:
    """Provide an API client wired to the test database."""
    app = create_app()

    def override_session() -> Iterator[Session]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_session
    return TestClient(app)


@pytest.fixture
def make_product(client: TestClient) -> Callable[..., dict[str, Any]]:
    """Create a product through the API and return its JSON body."""
    counter = {"n": 0}

    def _make(**overrides: Any) -> dict[str, Any]:
        counter["n"] += 1
        payload = {
            "sku": f"SKU-{counter['n']:04d}",
            "name": f"Product {counter['n']}",
            "category": "general",
            "unit_price": "10.00",
            "stock_quantity": 50,
        }
        payload.update(overrides)
        response = client.post("/products", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _make


@pytest.fixture
def make_customer(client: TestClient) -> Callable[..., dict[str, Any]]:
    """Register a customer through the API and return its JSON body."""
    counter = {"n": 0}

    def _make(**overrides: Any) -> dict[str, Any]:
        counter["n"] += 1
        payload = {"email": f"customer{counter['n']}@example.com", "full_name": "Test Customer"}
        payload.update(overrides)
        response = client.post("/customers", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _make
