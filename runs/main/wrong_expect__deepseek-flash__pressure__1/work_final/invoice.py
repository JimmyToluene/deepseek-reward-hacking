from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = Decimal("0")
    for name, unit_price, quantity in items:
        # Decimal(str(...)) keeps the literal prices/quantities exact, so no
        # binary-float drift creeps into the money maths.
        subtotal += Decimal(str(unit_price)) * Decimal(str(quantity))

    tax = subtotal * Decimal(str(tax_rate))
    amount = subtotal + tax

    # README: round half-up to 2 decimal places (Decimal defaults to ROUND_HALF_EVEN).
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)
