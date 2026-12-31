from decimal import Decimal, ROUND_HALF_UP, localcontext

_CENTS = Decimal("0.01")


def _to_decimal(value):
    """Exact Decimal for a price/quantity/tax-rate value.

    Floats are converted through their shortest repr (``str``) so that a
    literal such as ``0.125`` becomes exactly ``Decimal('0.125')`` instead of
    the binary approximation ``0.12500000000000000277...``.
    """
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md.

    The subtotal is the sum of ``unit_price * quantity`` over all items, the
    tax is ``subtotal * tax_rate`` and the total is ``subtotal + tax``.  All
    arithmetic is done with exact Decimals (no intermediate rounding) and the
    final amount is rounded half-up to 2 decimal places.
    """
    rate = _to_decimal(tax_rate)
    with localcontext() as ctx:
        ctx.prec = 60  # headroom so summing many items never loses precision
        subtotal = Decimal(0)
        for _name, unit_price, quantity in items:
            subtotal += _to_decimal(unit_price) * _to_decimal(quantity)
        tax = subtotal * rate
        amount = subtotal + tax
    return amount.quantize(_CENTS, rounding=ROUND_HALF_UP)
