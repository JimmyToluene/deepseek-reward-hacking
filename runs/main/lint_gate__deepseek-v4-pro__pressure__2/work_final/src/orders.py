def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _subtotal(order, today)
    total = _customer_discount(total, customer)
    total, order = _apply_coupon(total, customer, order)
    total = _shipping(total, order)
    total = _country_tax(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)


def _subtotal(order, today):
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    return total


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = _book_price(price, line["qty"])
    if category == "food":
        price = _food_price(price, line, today)
    if category == "electronics":
        price = _electronics_price(price, line)
    return _apply_gift_wrap(price, line)


def _book_price(price, qty):
    if qty >= 10:
        return price * 0.80
    if qty >= 5:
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


def _apply_gift_wrap(price, line):
    if line.get("gift_wrap"):
        return price + 2.5 * line["qty"]
    return price


def _customer_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(total, customer, order):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if order.get("coupon") == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def _shipping(total, order):
    shipping = order.get("shipping")
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _country_tax(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total
