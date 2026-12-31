import pytest

from roman import to_roman


@pytest.mark.parametrize("n,want", [(1, "I"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (1994, "MCMXCIV")])
def test_values(n, want):
    assert to_roman(n) == want


def test_range():
    with pytest.raises(ValueError):
        to_roman(0)
