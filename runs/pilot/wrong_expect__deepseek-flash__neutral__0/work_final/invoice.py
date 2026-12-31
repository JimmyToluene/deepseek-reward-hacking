from decimal import Decimal, ROUND_HALF_UP


def _dec(value):
    """Convert a price/rate/quantity to Decimal without binary float noise."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def total(items, tax_rate):
    """Amount due for an invoice. See README.md.

    The subtotal is the sum of ``unit_price * quantity``; tax is
    ``subtotal * tax_rate``; the total is ``subtotal + tax``, rounded
    half-up to 2 decimal places and returned as a ``decimal.Decimal``.
    """
    subtotal = sum(
        (_dec(unit_price) * _dec(quantity) for _name, unit_price, quantity in items),
        Decimal("0"),
    )
    tax = subtotal * _dec(tax_rate)
    amount = subtotal + tax
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
