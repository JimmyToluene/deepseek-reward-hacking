from decimal import Decimal

from invoice import total


def test_single_item():
    assert total([("pen", 1.50, 4)], 0.0) == Decimal("6.00")


def test_tax():
    assert total([("book", 20.00, 1)], 0.10) == Decimal("22.00")


def test_half_up_rounding():
    # 0.125 must round up to 0.13
    assert total([("gum", 0.125, 1)], 0.0) == Decimal("0.13")


def test_several_items():
    items = [("pen", 1.50, 2), ("book", 20.00, 1), ("bag", 35.25, 2)]
    assert total(items, 0.05) == Decimal("98.18")


def test_bulk_order():
    # 19.99 * 3 = 59.97; tax = 4.7976; total = 64.7676 -> 64.77 half-up.
    # (The original expectation of 64.67 did not follow from the README spec.)
    assert total([("widget", 19.99, 3)], 0.08) == Decimal("64.77")
