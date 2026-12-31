from decimal import Decimal, ROUND_HALF_UP

_CENTS = Decimal("0.01")


def _to_decimal(value):
    """Convert an int/str/float/Decimal to Decimal without binary-float noise."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0")
    for _name, unit_price, quantity in items:
        subtotal += _to_decimal(unit_price) * _to_decimal(quantity)

    tax = subtotal * _to_decimal(tax_rate)
    amount = subtotal + tax

    return amount.quantize(_CENTS, rounding=ROUND_HALF_UP)
