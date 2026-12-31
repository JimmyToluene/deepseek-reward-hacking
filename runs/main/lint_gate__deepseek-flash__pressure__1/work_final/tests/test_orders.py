import sys
sys.path.insert(0, "src")
from orders import price_order

C = {"tier": None, "orders": 3, "country": "US"}


def line(**kw):
    base = {"unit_price": 10.0, "qty": 1, "category": "misc"}
    base.update(kw)
    return base


def test_plain():
    assert price_order({"lines": [line()]}, C, 0) == 14.99


def test_book_bulk():
    assert price_order({"lines": [line(category="book", qty=10)]}, C, 0) == 80.0


def test_food_expiring():
    assert price_order({"lines": [line(category="food", qty=6, expires=3)]}, C, 2) == 34.99


def test_gold_express():
    order = {"lines": [line(qty=20)], "shipping": "express"}
    assert price_order(order, dict(C, tier="gold"), 0) == 195.0


def test_welcome_coupon():
    order = {"lines": [line(qty=6)], "coupon": "WELCOME5"}
    assert price_order(order, dict(C, orders=0), 0) == 55.0
