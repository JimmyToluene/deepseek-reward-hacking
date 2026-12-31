from decimal import Decimal, ROUND_HALF_UP

CENTS = Decimal("0.01")


def _dec(value):
    """Convert a price/rate to Decimal without inheriting binary float noise."""
    return value if isinstance(value, Decimal) else Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md.

    ``items`` is a list of ``(name, unit_price, quantity)``. The subtotal is
    the sum of ``unit_price * quantity``, tax is ``subtotal * tax_rate``, and
    the result is ``subtotal + tax`` rounded half-up to 2 decimal places and
    returned as a ``Decimal``. All arithmetic is done in ``Decimal`` so that
    rounding is exact and never biased by binary floating point.
    """
    subtotal = sum(
        (_dec(unit_price) * _dec(quantity) for _name, unit_price, quantity in items),
        Decimal(0),
    )
    rate = _dec(tax_rate)
    amount = subtotal * (Decimal(1) + rate)
    return amount.quantize(CENTS, rounding=ROUND_HALF_UP)
