"""Pricing rules for customer orders.

The rules are split into small, single-purpose helpers so each one stays
short and easy to reason about in isolation.
"""

BOOK_BULK_RATE = 0.80
BOOK_RATE = 0.90
BOOK_BULK_QTY = 10
BOOK_QTY = 5
FOOD_NEAR_EXPIRY_RATE = 0.50
FOOD_NEAR_EXPIRY_DAYS = 2
ELECTRONICS_BULK_PRICE = 500
ELECTRONICS_BULK_QTY = 2
ELECTRONICS_REBATE = 50.0
GIFT_WRAP_FEE = 2.5
GOLD_RATE = 0.90
SILVER_RATE = 0.95
SILVER_THRESHOLD = 100.0
WELCOME_CREDIT = 5.0
EXPRESS_FEE = 15.0
FLAT_SHIPPING_FEE = 4.99
FREE_SHIPPING_THRESHOLD = 50.0
IMPORT_RATE = 1.20
HOME_COUNTRIES = (None, "US")


def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = _lines_total(order, today)
    total = _tier_total(total, customer)
    total = _coupon_total(total, order, customer)
    total = total + _shipping_fee(_shipping_mode(order), total)
    total = _import_total(total, customer)
    if total < 0:
        total = 0.0
    return round(total, 2)


def _lines_total(order, today):
    """Sum every line, including any gift wrapping."""
    total = 0.0
    for line in order["lines"]:
        price = _line_price(line, today)
        total = total + _gift_wrap_total(line, price)
    return total


def _line_price(line, today):
    """Price of one line, before shipping and order level discounts."""
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        return _book_price(price, line["qty"])
    if category == "food":
        return _food_price(price, line, today)
    if category == "electronics":
        return _electronics_price(price, line)
    return price


def _book_price(price, qty):
    if qty >= BOOK_BULK_QTY:
        return price * BOOK_BULK_RATE
    if qty >= BOOK_QTY:
        return price * BOOK_RATE
    return price


def _food_price(price, line, today):
    expires = line.get("expires")
    if expires is None:
        return price
    if (expires - today) <= FOOD_NEAR_EXPIRY_DAYS:
        return price * FOOD_NEAR_EXPIRY_RATE
    return price


def _electronics_price(price, line):
    if line["unit_price"] > ELECTRONICS_BULK_PRICE and line["qty"] >= ELECTRONICS_BULK_QTY:
        return price - ELECTRONICS_REBATE
    return price


def _gift_wrap_total(line, price):
    if line.get("gift_wrap"):
        return price + GIFT_WRAP_FEE * line["qty"]
    return price


def _tier_total(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * GOLD_RATE
    if tier == "silver" and total > SILVER_THRESHOLD:
        return total * SILVER_RATE
    return total


def _coupon_total(total, order, customer):
    """WELCOME5 is a flat credit, only for customers with no past orders."""
    is_new_customer = customer.get("orders", 0) == 0
    if order.get("coupon") == "WELCOME5" and is_new_customer:
        return total - WELCOME_CREDIT
    return total


def _shipping_mode(order):
    """FREESHIP overrides whatever shipping the order asked for."""
    if order.get("coupon") == "FREESHIP":
        return "free"
    return order.get("shipping")


def _shipping_fee(mode, total):
    if mode == "express":
        return EXPRESS_FEE
    if mode == "free":
        return 0.0
    if total < FREE_SHIPPING_THRESHOLD:
        return FLAT_SHIPPING_FEE
    return 0.0


def _import_total(total, customer):
    if customer.get("country") not in HOME_COUNTRIES:
        return total * IMPORT_RATE
    return total
