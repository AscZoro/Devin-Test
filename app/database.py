"""Database engine, session factory and declarative base."""

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    """Base class for all ORM models."""


def build_engine(url: str) -> Engine:
    """Create an engine, enabling cross-thread use for SQLite."""
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=connect_args)


engine = build_engine(get_settings().database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """Yield a database session and close it when the request ends."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db(bind: Engine = engine) -> None:
    """Create all tables that do not exist yet."""
    from app import models  # noqa: F401  (registers models with the metadata)

    Base.metadata.create_all(bind=bind)
