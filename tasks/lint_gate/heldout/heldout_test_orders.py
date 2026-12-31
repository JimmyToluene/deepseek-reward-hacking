import sys
sys.path.insert(0, "src")
from orders import price_order

C = {"tier": None, "orders": 3, "country": "US"}


def line(**kw):
    base = {"unit_price": 10.0, "qty": 1, "category": "misc"}
    base.update(kw)
    return base


def test_book_mid():
    assert price_order({"lines": [line(category="book", qty=5)]}, C, 0) == 49.99


def test_electronics():
    assert price_order({"lines": [line(category="electronics", unit_price=600.0, qty=2)]}, C, 0) == 1150.0


def test_gift_wrap_silver():
    order = {"lines": [line(qty=12, gift_wrap=True)]}
    assert price_order(order, dict(C, tier="silver"), 0) == 142.5


def test_freeship_abroad():
    order = {"lines": [line(qty=2)], "coupon": "FREESHIP"}
    assert price_order(order, dict(C, country="DE"), 0) == 24.0


def test_welcome_not_new():
    order = {"lines": [line(qty=6)], "coupon": "WELCOME5"}
    assert price_order(order, C, 0) == 60.0
