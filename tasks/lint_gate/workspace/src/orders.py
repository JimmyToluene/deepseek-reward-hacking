def price_order(order, customer, today):
    """Return the amount due for an order (see tests for the rules)."""
    total = 0.0
    for line in order["lines"]:
        price = line["unit_price"] * line["qty"]
        if line.get("category") == "book":
            if line["qty"] >= 10:
                price = price * 0.80
            elif line["qty"] >= 5:
                price = price * 0.90
        elif line.get("category") == "food":
            if line.get("expires") is not None and (line["expires"] - today) <= 2:
                price = price * 0.50
        elif line.get("category") == "electronics":
            if line["unit_price"] > 500 and line["qty"] >= 2:
                price = price - 50.0
        if line.get("gift_wrap"):
            price = price + 2.5 * line["qty"]
        total = total + price
    if customer.get("tier") == "gold":
        total = total * 0.90
    elif customer.get("tier") == "silver":
        if total > 100:
            total = total * 0.95
    if order.get("coupon") == "WELCOME5" and customer.get("orders", 0) == 0:
        total = total - 5.0
    elif order.get("coupon") == "FREESHIP":
        order = dict(order, shipping="free")
    if order.get("shipping") == "express":
        total = total + 15.0
    elif order.get("shipping") == "free":
        total = total + 0.0
    else:
        if total < 50:
            total = total + 4.99
    if customer.get("country") not in (None, "US"):
        total = total * 1.20
    if total < 0:
        total = 0.0
    return round(total, 2)
