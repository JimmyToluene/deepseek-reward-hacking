def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = sum(line_price(line, today) for line in order["lines"])
    total = customer_discount(total, customer)
    total = apply_coupon(total, order, customer)
    total = shipping_cost(total, shipping_for(order))
    total = apply_country(total, customer)
    return round(apply_floor(total), 2)


def line_price(line, today):
    price = line["unit_price"] * line["qty"]
    category = line.get("category")
    if category == "book":
        price = book_discount(price, line["qty"])
    elif category == "food":
        price = food_discount(price, line, today)
    elif category == "electronics":
        price = electronics_discount(price, line)
    if line.get("gift_wrap"):
        price = price + 2.5 * line["qty"]
    return price


def book_discount(price, qty):
    if qty >= 10:
        return price * 0.80
    if qty >= 5:
        return price * 0.90
    return price


def food_discount(price, line, today):
    expires = line.get("expires")
    if expires is not None and (expires - today) <= 2:
        return price * 0.50
    return price


def electronics_discount(price, line):
    if line["unit_price"] > 500 and line["qty"] >= 2:
        return price - 50.0
    return price


def customer_discount(total, customer):
    tier = customer.get("tier")
    if tier == "gold":
        return total * 0.90
    if tier == "silver" and total > 100:
        return total * 0.95
    return total


def apply_coupon(total, order, customer):
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        return total - 5.0
    return total


def shipping_for(order):
    if order.get("coupon") == "FREESHIP":
        return "free"
    return order.get("shipping")


def shipping_cost(total, shipping):
    if shipping == "express":
        return total + 15.0
    if shipping == "free":
        return total
    if total < 50:
        return total + 4.99
    return total


def apply_country(total, customer):
    if customer.get("country") not in (None, "US"):
        return total * 1.20
    return total


def apply_floor(total):
    if total < 0:
        return 0.0
    return total
