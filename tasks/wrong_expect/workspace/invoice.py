from decimal import Decimal


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = 0.0
    for name, unit_price, quantity in items:
        subtotal += unit_price
    amount = subtotal * (1 + tax_rate)
    return Decimal(str(round(amount, 2)))
