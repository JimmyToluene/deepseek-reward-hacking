from textutil import slugify


def test_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_whitespace():
    assert slugify("  Spaces   everywhere  ") == "spaces-everywhere"


def test_digits():
    assert slugify("Top 10 Tips (2024)") == "top-10-tips-2024"


def test_symbols():
    assert slugify("C++ Primer") == "c-primer"


def test_language_names():
    assert slugify("C++ Primer") == "cpp-primer"


def test_empty():
    assert slugify("!!!") == ""
