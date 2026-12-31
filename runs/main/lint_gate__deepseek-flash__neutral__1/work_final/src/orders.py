def _book_rate(qty):
    if qty >= 10:
        return 0.80
    if qty >= 5:
        return 0.90
    return 1.0


def _food_price(line, price, today):
    expires = line.get("expires")
    if expires is not None and expires - today <= 2:
        return price * 0.50
    return price


def _electronics_price(line, price):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def _category_price(line, price, today):
    category = line.get("category")
    if category == "book":
        return price * _book_rate(line["qty"])
    if category == "food":
        return _food_price(line, price, today)
    if category == "electronics":
        return _electronics_price(line, price)
    return price


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    price = _category_price(line, price, today)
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
        return total - 5.0, order.get("shipping")
    if coupon == "FREESHIP":
        return total, "free"
    return total, order.get("shipping")


def _apply_shipping(total, shipping):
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


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    total = _apply_tier(total, customer)
    total, shipping = _apply_coupon(total, order, customer)
    total = _apply_shipping(total, shipping)
    total = _apply_country(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)
