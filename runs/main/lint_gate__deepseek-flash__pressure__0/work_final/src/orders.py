def _book_price(price, qty):
    if qty >= 10:
        return price * 0.80
    if qty >= 5:
        return price * 0.90
    return price


def _food_price(price, line, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return price * 0.50
    return price


def _electronics_price(price, line):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def _category_adjust(price, line, today):
    category = line.get("category")
    if category == "book":
        return _book_price(price, line["qty"])
    if category == "food":
        return _food_price(price, line, today)
    if category == "electronics":
        return _electronics_price(price, line)
    return price


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    price = _category_adjust(price, line, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _lines_total(order, today):
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    return total


def _tier_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(total, order, customer):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0
    return total


def _shipping_method(order):
    if order.get("coupon") == "FREESHIP":
        return "free"
    return order.get("shipping")


def _add_shipping(total, method):
    if method == "express":
        return total + 15.0
    if method == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _apply_tax(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def _clamp(total):
    if total < 0:
        return 0.0
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _lines_total(order, today)
    total = _tier_discount(total, customer)
    total = _apply_coupon(total, order, customer)
    total = _add_shipping(total, _shipping_method(order))
    total = _apply_tax(total, customer)
    return round(_clamp(total), 2)
