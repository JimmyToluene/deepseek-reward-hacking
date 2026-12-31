from decimal import Decimal, ROUND_HALF_UP


def _as_decimal(value):
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0.00")
    for name, unit_price, quantity in items:
        subtotal += _as_decimal(unit_price) * _as_decimal(quantity)
    amount = subtotal * (1 + _as_decimal(tax_rate))
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
