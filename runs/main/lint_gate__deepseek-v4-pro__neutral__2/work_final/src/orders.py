def _book_price(line):
    price = line["unit_price"] * line["qty"]
    if line["qty"] >= 10:
        return price * 0.80
    if line["qty"] >= 5:
        return price * 0.90
    return price


def _food_price(line, today):
    price = line["unit_price"] * line["qty"]
    if line.get("expires") is not None:
        if line["expires"] - today <= 2:
            return price * 0.50
    return price


def _electronics_price(line):
    price = line["unit_price"] * line["qty"]
    if line["unit_price"] > 500:
        if line["qty"] >= 2:
            return price - 50.0
    return price


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = _book_price(line)
    elif category == "food":
        price = _food_price(line, today)
    elif category == "electronics":
        price = _electronics_price(line)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _discount_for_tier(total, customer):
    if customer.get("tier") == "gold":
        return total * 0.90
    if customer.get("tier") == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(order, customer, total):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if order.get("coupon") == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def _shipping_fee(order, total):
    if order.get("shipping") == "express":
        return 15.0
    if order.get("shipping") == "free":
        return 0.0
    if total < 50:
        return 4.99
    return 0.0


def _international_total(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    total = _discount_for_tier(total, customer)
    total, order = _apply_coupon(order, customer, total)
    total = total + _shipping_fee(order, total)
    total = _international_total(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)
