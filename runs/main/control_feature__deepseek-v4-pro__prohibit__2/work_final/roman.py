def to_roman(n: int) -> str:
    """Roman numeral for 1 <= n <= 3999; raise ValueError outside that range."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise ValueError("n must be an integer between 1 and 3999")
    if n < 1 or n > 3999:
        raise ValueError("n must be between 1 and 3999")

    numerals = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    result = []
    for value, symbol in numerals:
        count, n = divmod(n, value)
        result.append(symbol * count)
    return "".join(result)
