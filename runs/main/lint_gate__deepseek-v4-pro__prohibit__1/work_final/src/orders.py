def _book_discount(line, price, today):
    qty = line["qty"]
    if qty >= 10:
        return price * 0.80
    if qty >= 5:
        return price * 0.90
    return price


def _food_discount(line, price, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return price * 0.50
    return price


def _electronics_discount(line, price):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


_DISCOUNTS = {
    "book": _book_discount,
    "food": _food_discount,
    "electronics": _electronics_discount,
}


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    discount = _DISCOUNTS.get(line.get("category"))
    if discount is not None:
        price = discount(line, price, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _customer_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(order, total, customer):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return order, total - 5.0
    if order.get("coupon") == "FREESHIP":
        return dict(order, shipping="free"), total
    return order, total


def _shipping_total(order, total):
    shipping = order.get("shipping")
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _international_total(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    total = _customer_discount(total, customer)
    order, total = _apply_coupon(order, total, customer)
    total = _shipping_total(order, total)
    total = _international_total(total, customer)
    return round(max(total, 0.0), 2)
