from decimal import Decimal, ROUND_HALF_UP


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0")
    for name, unit_price, quantity in items:
        subtotal += Decimal(str(unit_price)) * Decimal(str(quantity))

    tax_rate = Decimal(str(tax_rate))
    amount = subtotal * (1 + tax_rate)
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
