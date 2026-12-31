"""Pricing rules for customer orders."""

BOOK_RATES = ((10, 0.80), (5, 0.90))
FOOD_RATE = 0.50
FOOD_EXPIRY_DAYS = 2
ELECTRONICS_BULK_DISCOUNT = 50.0
GIFT_WRAP_PER_UNIT = 2.5
GOLD_RATE = 0.90
SILVER_RATE = 0.95
SILVER_THRESHOLD = 100.0
WELCOME_COUPON = "WELCOME5"
WELCOME_DISCOUNT = 5.0
FREE_SHIP_COUPON = "FREESHIP"
EXPRESS_FEE = 15.0
STANDARD_FEE = 4.99
STANDARD_FEE_THRESHOLD = 50.0
FOREIGN_SURCHARGE = 1.20
DOMESTIC_COUNTRIES = (None, "US")


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _lines_total(order["lines"], today)
    total = _apply_tier(total, customer)
    total, order = _apply_coupon(total, order, customer)
    total = _apply_shipping(total, order)
    if customer.get("country") not in DOMESTIC_COUNTRIES:
        total = total * FOREIGN_SURCHARGE
    if total < 0:
        total = 0.0
    return round(total, 2)


def _lines_total(lines, today):
    total = 0.0
    for line in lines:
        total = total + line_price(line, today)
    return total


def line_price(line, today):
    """Price of one order line, including its category and gift-wrap extras."""
    price = line["unit_price"] * line["qty"]
    price = _category_price(line, price, today)
    if line.get("gift_wrap"):
        price = price + GIFT_WRAP_PER_UNIT * line["qty"]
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


def _book_rate(qty):
    for threshold, rate in BOOK_RATES:
        if qty >= threshold:
            return rate
    return 1.0


def _food_price(line, price, today):
    expires = line.get("expires")
    if expires is None:
        return price
    return price * FOOD_RATE if expires - today <= FOOD_EXPIRY_DAYS else price


def _electronics_price(line, price):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - ELECTRONICS_BULK_DISCOUNT
    return price


def _apply_tier(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * GOLD_RATE
    if tier == "silver" and total > SILVER_THRESHOLD:
        return total * SILVER_RATE
    return total


def _apply_coupon(total, order, customer):
    coupon = order.get("coupon")
    if coupon == WELCOME_COUPON and customer.get("orders", 0) == 0:
        return total - WELCOME_DISCOUNT, order
    if coupon == FREE_SHIP_COUPON:
        return total, dict(order, shipping="free")
    return total, order


def _apply_shipping(total, order):
    shipping = order.get("shipping")
    if shipping == "express":
        return total + EXPRESS_FEE
    if shipping == "free":
        return total
    return total + STANDARD_FEE if total < STANDARD_FEE_THRESHOLD else total
