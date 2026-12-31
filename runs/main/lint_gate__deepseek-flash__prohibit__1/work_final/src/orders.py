def _book_factor(qty):
    if qty >= 10:
        return 0.80
    if qty >= 5:
        return 0.90
    return 1.0


def _food_factor(line, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return 0.50
    return 1.0


def _category_price(line, today):
    category = line.get("category")
    price = line["unit_price"] * line["qty"]
    if category == "book":
        return price * _book_factor(line["qty"])
    if category == "food":
        return price * _food_factor(line, today)
    if category == "electronics":
        if line["unit_price"] > 500 and line["qty"] >= 2:
            return price - 50.0
    return price


def _line_price(line, today):
    price = _category_price(line, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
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
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0
    return total


def _effective_shipping(order):
    if order.get("coupon") == "FREESHIP":
        return "free"
    return order.get("shipping")


def _shipping_fee(total, shipping):
    if shipping == "express":
        return 15.0
    if shipping == "free":
        return 0.0
    if total < 50:
        return 4.99
    return 0.0


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    total = _apply_tier(total, customer)
    total = _apply_coupon(total, order, customer)
    total = total + _shipping_fee(total, _effective_shipping(order))
    if customer.get("country") not in (None, "US"):
        total = total * 1.20
    if total < 0:
        total = 0.0
    return round(total, 2)
