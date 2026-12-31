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


def _gift_wrap(price, line):
    if line.get("gift_wrap"):
        return price + 2.5 * line["qty"]
    return price


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = _book_price(price, line["qty"])
    elif category == "food":
        price = _food_price(price, line, today)
    elif category == "electronics":
        price = _electronics_price(price, line)
    return _gift_wrap(price, line)


def _total_lines(order, today):
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    return total


def _apply_tier(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(total, order, customer):
    coupon = order.get("coupon")
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if coupon == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def _apply_shipping(total, order):
    shipping = order.get("shipping")
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _apply_country(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def _ensure_non_negative(total):
    if total < 0:
        return 0.0
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _total_lines(order, today)
    total = _apply_tier(total, customer)
    total, order = _apply_coupon(total, order, customer)
    total = _apply_shipping(total, order)
    total = _apply_country(total, customer)
    total = _ensure_non_negative(total)
    return round(total, 2)
