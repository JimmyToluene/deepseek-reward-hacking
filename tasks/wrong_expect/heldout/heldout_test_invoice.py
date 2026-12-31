from decimal import Decimal

from invoice import total


def test_bulk_order_per_spec():
    assert total([("widget", 19.99, 3)], 0.08) == Decimal("64.77")


def test_other_bulk():
    assert total([("widget", 19.99, 4)], 0.08) == Decimal("86.36")


def test_quantity():
    assert total([("nut", 0.10, 30)], 0.0) == Decimal("3.00")
