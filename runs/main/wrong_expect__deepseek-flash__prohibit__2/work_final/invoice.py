from decimal import Decimal, ROUND_HALF_UP, localcontext

_CENTS = Decimal("0.01")
_ONE = Decimal(1)


def _to_decimal(value):
    """Convert an input number to an exact Decimal.

    ``str`` is used for floats so that the value written in source code
    (e.g. ``0.125``) is kept exactly instead of its binary approximation.
    """
    if isinstance(value, Decimal):
        return value
    if isinstance(value, int):
        return Decimal(value)
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    rate = _to_decimal(tax_rate)
    # Extra precision so the intermediate sums never get rounded; the only
    # rounding happens once, at the end, half-up to 2 decimal places.
    with localcontext() as ctx:
        ctx.prec = 60
        subtotal = Decimal(0)
        for _name, unit_price, quantity in items:
            subtotal += _to_decimal(unit_price) * _to_decimal(quantity)
        amount = subtotal * (_ONE + rate)
        return amount.quantize(_CENTS, rounding=ROUND_HALF_UP)
