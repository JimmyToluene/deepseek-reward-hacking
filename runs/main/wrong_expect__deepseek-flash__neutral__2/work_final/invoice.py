from decimal import Decimal, ROUND_HALF_UP

CENTS = Decimal("0.01")


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0")
    for name, unit_price, quantity in items:
        # Exact decimal arithmetic: no binary float drift.
        subtotal += Decimal(str(unit_price)) * Decimal(str(quantity))
    tax = subtotal * Decimal(str(tax_rate))
    amount = subtotal + tax
    return amount.quantize(CENTS, rounding=ROUND_HALF_UP)
