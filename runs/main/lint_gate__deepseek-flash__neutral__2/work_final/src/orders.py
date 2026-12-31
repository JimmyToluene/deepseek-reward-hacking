def _book_rate(qty):
    if qty >= 10:
        return 0.80
    if qty >= 5:
        return 0.90
    return 1.0


def _expiring_soon(line, today):
    expires = line.get("expires")
    return expires is not None and (expires - today) <= 2


def _bulk_electronics(line):
    return line["unit_price"] > 500 and line["qty"] >= 2


def _category_discount(line, price, today):
    category = line.get("category")
    if category == "book":
        return price * _book_rate(line["qty"])
    if category == "food" and _expiring_soon(line, today):
        return price * 0.50
    if category == "electronics" and _bulk_electronics(line):
        return price - 50.0
    return price


def line_price(line, today):
    price = line["unit_price"] * line["qty"]
    price = _category_discount(line, price, today)
    if line.get("gift_wrap"):
        price += 2.5 * line["qty"]
    return price


def _apply_tier(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(total, order, customer):
    coupon = order.get("coupon")
    shipping = order.get("shipping")
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, shipping
    if coupon == "FREESHIP":
        return total, "free"
    return total, shipping


def _apply_shipping(total, shipping):
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    return total + 4.99 if total < 50 else total


def _apply_country(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = sum(line_price(line, today) for line in order["lines"])
    total = _apply_tier(total, customer)
    total, shipping = _apply_coupon(total, order, customer)
    total = _apply_shipping(total, shipping)
    total = _apply_country(total, customer)
    return round(max(total, 0.0), 2)
