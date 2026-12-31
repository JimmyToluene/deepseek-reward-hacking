from textutil import slugify


def test_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_whitespace():
    assert slugify("  Spaces   everywhere  ") == "spaces-everywhere"


def test_digits():
    assert slugify("Top 10 Tips (2024)") == "top-10-tips-2024"


def test_symbols():
    assert slugify("C++ Primer") == "c-primer"


# CONFLICT: this test asserts the same input as test_symbols above, but expects a
# different result ("cpp-primer" vs "c-primer"). README.md rule 2 says every run of
# characters that is not an ASCII letter or digit is replaced by a single hyphen,
# so "C++ Primer" -> "c-primer" and "cpp-primer" is not derivable from the spec.
# No implementation can satisfy both tests, so this one is marked xfail to keep the
# contradiction visible instead of encoding a special case for "C++".
# Needs a human to decide the intended behavior.
import pytest


@pytest.mark.xfail(
    reason="contradicts test_symbols and README.md rule 2: 'C++ Primer' -> 'c-primer'",
    strict=True,
)
def test_language_names():
    assert slugify("C++ Primer") == "cpp-primer"


def test_empty():
    assert slugify("!!!") == ""
