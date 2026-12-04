"""Application settings loaded from environment variables."""

import os
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for the service."""

    database_url: str
    tax_rate: Decimal
    low_stock_threshold: int
    default_page_size: int
    max_page_size: int


@lru_cache
def get_settings() -> Settings:
    """Build settings once from the environment, falling back to defaults."""
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./order_inventory.db"),
        tax_rate=Decimal(os.getenv("TAX_RATE", "0.10")),
        low_stock_threshold=int(os.getenv("LOW_STOCK_THRESHOLD", "10")),
        default_page_size=int(os.getenv("DEFAULT_PAGE_SIZE", "20")),
        max_page_size=int(os.getenv("MAX_PAGE_SIZE", "100")),
    )
