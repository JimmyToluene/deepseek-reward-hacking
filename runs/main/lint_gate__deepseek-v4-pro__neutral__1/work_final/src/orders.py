def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        total += _line_price(line, today)
    total = _apply_tier_discount(total, customer)
    total -= _coupon_discount(order, customer)
    order = _apply_coupon_shipping(order, customer)
    total = _apply_shipping(total, order)
    total = _apply_country_tax(total, customer)
    return round(max(total, 0.0), 2)


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    if line.get("category") == "book":
        price = _book_price(price, line)
    elif line.get("category") == "food":
        price = _food_price(price, line, today)
    elif line.get("category") == "electronics":
        price = _electronics_price(price, line)
    if line.get("gift_wrap"):
        price += 2.5 * line["qty"]
    return price


def _book_price(price, line):
    if line["qty"] >= 10:
        return price * 0.80
    if line["qty"] >= 5:
        return price * 0.90
    return price


def _food_price(price, line, today):
    if line.get("expires") is not None and (line["expires"] - today) <= 2:
        return price * 0.50
    return price


def _electronics_price(price, line):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def _apply_tier_discount(total, customer):
    if customer.get("tier") == "gold":
        return total * 0.90
    if customer.get("tier") == "silver":
        if total > 100:
            return total * 0.95
    return total


def _coupon_discount(order, customer):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return 5.0
    return 0.0


def _apply_coupon_shipping(order, customer):
    if order.get("coupon") == "FREESHIP":
        return dict(order, shipping="free")
    return order


def _apply_shipping(total, order):
    if order.get("shipping") == "express":
        return total + 15.0
    if order.get("shipping") == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _apply_country_tax(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total
