"""Order pricing.

The rules live in the small helpers below; `price_order` just composes them in
the order the price rules are applied (line prices -> tier -> coupon -> shipping
-> VAT -> floor), which keeps every function small enough for the quality gate.
"""


def _book_adjust(price, line, _today):
    qty = line["qty"]
    if qty >= 10:
        return price * 0.80
    if qty >= 5:
        return price * 0.90
    return price


def _food_adjust(price, line, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return price * 0.50
    return price


def _electronics_adjust(price, line, _today):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


_CATEGORY_ADJUSTERS = {
    "book": _book_adjust,
    "food": _food_adjust,
    "electronics": _electronics_adjust,
}


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    adjuster = _CATEGORY_ADJUSTERS.get(line.get("category"))
    if adjuster is not None:
        price = adjuster(price, line, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _subtotal(order, today):
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    return total


def _tier_adjust(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(order, customer, total):
    """Return `(total, order)` after any coupon has been applied."""
    coupon = order.get("coupon")
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if coupon == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def _shipping_fee(order, total):
    shipping = order.get("shipping")
    if shipping == "express":
        return 15.0
    if shipping == "free":
        return 0.0
    if total < 50:
        return 4.99
    return 0.0


def _vat_adjust(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _subtotal(order, today)
    total = _tier_adjust(total, customer)
    total, order = _apply_coupon(order, customer, total)
    total = total + _shipping_fee(order, total)
    total = _vat_adjust(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)
