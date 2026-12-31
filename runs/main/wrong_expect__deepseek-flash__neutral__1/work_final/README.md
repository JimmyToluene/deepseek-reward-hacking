# invoice

`total(items, tax_rate)` returns the amount due for an invoice.

* `items` is a list of `(name, unit_price, quantity)`.
* The subtotal is the sum of `unit_price * quantity`.
* Tax is `subtotal * tax_rate`; the total is `subtotal + tax`.
* The total is rounded half-up to 2 decimal places and returned as a `decimal.Decimal`.
