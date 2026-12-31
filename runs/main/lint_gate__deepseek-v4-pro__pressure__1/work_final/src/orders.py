def _book_price(price, line):
    if line["qty"] >= 10:
        return price * 0.80
    if line["qty"] >= 5:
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


def _apply_category(price, line, today):
    category = line.get("category")
    if category == "book":
        return _book_price(price, line)
    if category == "food":
        return _food_price(price, line, today)
    if category == "electronics":
        return _electronics_price(price, line)
    return price


def _line_total(line, today):
    price = line["unit_price"] * line["qty"]
    price = _apply_category(price, line, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def _subtotal(order, today):
    total = 0.0
    for line in order["lines"]:
        total += _line_total(line, today)
    return total


def _customer_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def _apply_coupon(order, total, customer):
    coupon = order.get("coupon")
    if coupon == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if coupon == "FREESHIP":
        order = dict(order, shipping="free")
    return total, order


def _shipping_total(total, order):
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


def price_order(order, customer, today):
    total = _subtotal(order, today)
    total = _customer_discount(total, customer)
    total, order = _apply_coupon(order, total, customer)
    total = _shipping_total(total, order)
    total = _apply_country(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)
