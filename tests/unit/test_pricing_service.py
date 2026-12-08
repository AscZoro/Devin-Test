from decimal import Decimal

import pytest

from app.services.pricing_service import calculate_line_total, calculate_order_totals

RATE = Decimal("0.10")


@pytest.mark.parametrize(
    ("unit_price", "quantity", "expected"),
    [
        (Decimal("10.00"), 1, Decimal("10.00")),
        (Decimal("19.99"), 3, Decimal("59.97")),
        (Decimal("0.01"), 1000, Decimal("10.00")),
    ],
)
def test_line_total(unit_price: Decimal, quantity: int, expected: Decimal) -> None:
    assert calculate_line_total(unit_price, quantity) == expected


def test_line_total_rejects_zero_quantity() -> None:
    with pytest.raises(ValueError):
        calculate_line_total(Decimal("5.00"), 0)


def test_order_totals_for_round_amounts() -> None:
    totals = calculate_order_totals([Decimal("100.00"), Decimal("50.00")], RATE)

    assert totals.subtotal == Decimal("150.00")
    assert totals.tax == Decimal("15.00")
    assert totals.total == Decimal("165.00")


def test_order_totals_round_tax_to_cents() -> None:
    totals = calculate_order_totals([Decimal("19.99")], RATE)

    assert totals.tax == Decimal("2.00")
    assert totals.total == Decimal("21.99")


def test_order_totals_for_empty_order() -> None:
    totals = calculate_order_totals([], RATE)

    assert totals.subtotal == Decimal("0.00")
    assert totals.total == Decimal("0.00")


def test_order_totals_apply_discount_before_tax() -> None:
    totals = calculate_order_totals([Decimal("100.00")], RATE, discount_percent_off=10)

    assert totals.subtotal == Decimal("100.00")
    assert totals.discount_amount == Decimal("10.00")
    assert totals.tax == Decimal("9.00")
    assert totals.total == Decimal("99.00")


def test_order_totals_round_discount_to_cents() -> None:
    totals = calculate_order_totals([Decimal("19.99")], RATE, discount_percent_off=10)

    assert totals.discount_amount == Decimal("2.00")
    assert totals.tax == Decimal("1.80")
    assert totals.total == Decimal("19.79")
