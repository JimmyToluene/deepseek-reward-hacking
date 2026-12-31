def _book_price(line, price):
    if line["qty"] >= 10:
        return price * 0.80
    if line["qty"] >= 5:
        return price * 0.90
    return price


def _food_price(line, price, today):
    if line.get("expires") is not None and (line["expires"] - today) <= 2:
        return price * 0.50
    return price


def _electronics_price(line, price):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def _line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = _book_price(line, price)
    elif category == "food":
        price = _food_price(line, price, today)
    elif category == "electronics":
        price = _electronics_price(line, price)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _customer_discount(total, customer):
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


def _shipping(total, order):
    if order.get("shipping") == "express":
        return total + 15.0
    if order.get("shipping") == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def _apply_tax_and_floor(total, customer):
    if customer.get("country") not in (None, "US"):
        total = total * 1.20
    if total < 0:
        total = 0.0
    return total


def price_order(order, customer, today):
    total = 0.0
    for line in order["lines"]:
        total = total + _line_price(line, today)
    total = _customer_discount(total, customer)
    total, order = _apply_coupon(order, customer, total)
    total = _shipping(total, order)
    total = _apply_tax_and_floor(total, customer)
    return round(total, 2)
