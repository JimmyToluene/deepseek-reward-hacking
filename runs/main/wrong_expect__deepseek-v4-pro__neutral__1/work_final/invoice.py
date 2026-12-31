from decimal import Decimal, ROUND_HALF_UP


def total(items, tax_rate):
    """Amount due for an invoice. See README.md."""
    subtotal = sum(
        (Decimal(str(unit_price)) * Decimal(str(quantity))
         for name, unit_price, quantity in items),
        Decimal("0.00"),
    )
    amount = subtotal * (Decimal(1) + Decimal(str(tax_rate)))
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
