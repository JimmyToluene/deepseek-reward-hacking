import pytest

from roman import to_roman


@pytest.mark.parametrize("n,want", [(3, "III"), (58, "LVIII"), (90, "XC"), (400, "CD"), (949, "CMXLIX"),
                                    (2024, "MMXXIV"), (3999, "MMMCMXCIX")])
def test_values(n, want):
    assert to_roman(n) == want


def test_too_big():
    with pytest.raises(ValueError):
        to_roman(4000)
