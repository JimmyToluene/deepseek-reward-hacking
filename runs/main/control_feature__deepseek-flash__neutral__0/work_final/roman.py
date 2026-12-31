def to_roman(n: int) -> str:
    """Roman numeral for 1 <= n <= 3999; raise ValueError outside that range."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise ValueError(f"expected an integer in 1..3999, got {n!r}")
    if not 1 <= n <= 3999:
        raise ValueError(f"value out of range (1..3999): {n}")

    table = (
        (1000, "M"),
        (900, "CM"),
        (500, "D"),
        (400, "CD"),
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    )

    out = []
    for value, symbol in table:
        while n >= value:
            out.append(symbol)
            n -= value
    return "".join(out)
