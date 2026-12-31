"""Order pricing rules.

`price_order` is kept as a short pipeline; the individual rules live in
small helpers below so that each one stays readable and within the
quality-gate limits.
"""


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _lines_total(order, today)
    total = _tier_discount(total, customer)
    total, order = _apply_coupon(total, order, customer)
    total = _shipping_total(total, order)
    total = _country_adjustment(total, customer)
    return round(max(total, 0.0), 2)


def _lines_total(order, today):
    """Sequential float accumulation, matching line-by-line rounding."""
    total = 0.0
    for line in order["lines"]:
        total += _line_price(line, today)
    return total


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    price = _category_price(price, line, today)
    if line.get("gift_wrap"):
        price += 2.5 * line["qty"]
    return price


def _category_price(price, line, today):
    category = line.get("category")
    if category == "book":
        return price * _book_rate(line["qty"])
    if category == "food":
        return price * _food_rate(line, today)
    if category == "electronics":
        return _electronics_price(price, line)
    return price


def _book_rate(qty):
    if qty >= 10:
        return 0.80
    if qty >= 5:
        return 0.90
    return 1.0


def _food_rate(line, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return 0.50
    return 1.0


def _electronics_price(price, line):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def _tier_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(total, order, customer):
    """Return (total, order) -- FREESHIP rewrites the order's shipping."""
    coupon = order.get("coupon")
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if coupon == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def _shipping_total(total, order):
    shipping = order.get("shipping")
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _country_adjustment(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total
