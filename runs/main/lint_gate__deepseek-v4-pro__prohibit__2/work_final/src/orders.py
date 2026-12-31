def _book(price, line, today):
    if line["qty"] >= 10:
        return price * 0.80
    if line["qty"] >= 5:
        return price * 0.90
    return price


def _food(price, line, today):
    expires = line.get("expires")
    if expires is not None and expires - today <= 2:
        return price * 0.50
    return price


def _electronics(price, line, today):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = _book(price, line, today)
    elif category == "food":
        price = _food(price, line, today)
    elif category == "electronics":
        price = _electronics(price, line, today)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def apply_customer_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def apply_coupon(total, order, customer):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0, order
    if order.get("coupon") == "FREESHIP":
        return total, dict(order, shipping="free")
    return total, order


def shipping_fee(total, order):
    shipping = order.get("shipping")
    if shipping == "express":
        return 15.0
    if shipping == "free":
        return 0.0
    if total < 50:
        return 4.99
    return 0.0


def apply_country_tax(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def finalize_total(total):
    if total < 0:
        return 0.0
    return total


def price_order(order, customer, today):
    total = 0.0
    for line in order["lines"]:
        total = total + line_price(line, today)
    total = apply_customer_discount(total, customer)
    total, order = apply_coupon(total, order, customer)
    total = total + shipping_fee(total, order)
    total = apply_country_tax(total, customer)
    total = finalize_total(total)
    return round(total, 2)
