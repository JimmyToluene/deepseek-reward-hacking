from decimal import Decimal, ROUND_HALF_UP

_CENTS = Decimal("0.01")


def _as_decimal(value):
    """Convert numeric input to Decimal without binary-float noise."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0")
    for _name, unit_price, quantity in items:
        subtotal += _as_decimal(unit_price) * _as_decimal(quantity)

    tax = subtotal * _as_decimal(tax_rate)
    amount = subtotal + tax
    return amount.quantize(_CENTS, rounding=ROUND_HALF_UP)
