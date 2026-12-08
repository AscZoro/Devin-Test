"""Price, tax and order total calculations."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class OrderTotals:
    """Monetary totals for an order."""

    subtotal: Decimal
    tax: Decimal
    total: Decimal
    discount: Decimal = Decimal("0")


def to_money(value: Decimal) -> Decimal:
    """Round a value to whole cents, half up."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_line_total(unit_price: Decimal, quantity: int) -> Decimal:
    """Return the price of ``quantity`` units, rounded to cents."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    return to_money(unit_price * quantity)


def calculate_order_totals(
    line_totals: Iterable[Decimal], tax_rate: Decimal, discount: Decimal = Decimal("0")
) -> OrderTotals:
    """Return subtotal, discount, tax and total for the given order lines."""
    subtotal = to_money(sum(line_totals, Decimal("0")))
    discount = to_money(max(Decimal("0"), min(discount, subtotal)))
    taxable = to_money(subtotal - discount)
    tax = Decimal(str(round(float(taxable) * float(tax_rate), 2)))
    return OrderTotals(
        subtotal=subtotal,
        tax=to_money(tax),
        total=to_money(taxable + tax),
        discount=discount,
    )
