"""Price, tax and order total calculations."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class OrderTotals:
    """Monetary totals for an order."""

    subtotal: Decimal
    discount_amount: Decimal
    tax: Decimal
    total: Decimal


def to_money(value: Decimal) -> Decimal:
    """Round a value to whole cents, half up."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_line_total(unit_price: Decimal, quantity: int) -> Decimal:
    """Return the price of ``quantity`` units, rounded to cents."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    return to_money(unit_price * quantity)


def calculate_discount_amount(subtotal: Decimal, percent_off: int) -> Decimal:
    """Return the discount for ``percent_off`` percent of ``subtotal``."""
    return to_money(subtotal * Decimal(percent_off) / Decimal(100))


def calculate_order_totals(
    line_totals: Iterable[Decimal], tax_rate: Decimal, discount_percent_off: int | None = None
) -> OrderTotals:
    """Return subtotal, discount, tax and total for the given order lines."""
    subtotal = to_money(sum(line_totals, Decimal("0")))
    discount_amount = (
        calculate_discount_amount(subtotal, discount_percent_off)
        if discount_percent_off is not None
        else Decimal("0.00")
    )
    taxable_subtotal = subtotal - discount_amount
    tax = Decimal(str(round(float(taxable_subtotal) * float(tax_rate), 2)))
    tax = to_money(tax)
    return OrderTotals(
        subtotal=subtotal,
        discount_amount=discount_amount,
        tax=tax,
        total=to_money(taxable_subtotal + tax),
    )
