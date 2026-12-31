def to_roman(n: int) -> str:
    """Roman numeral for 1 <= n <= 3999; raise ValueError outside that range."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError(f"expected an integer in 1..3999, got {n!r}")
    if not 1 <= n <= 3999:
        raise ValueError(f"n must be in range 1..3999, got {n}")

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
    remaining = n
    for value, symbol in table:
        count, remaining = divmod(remaining, value)
        if count:
            out.append(symbol * count)
    return "".join(out)
