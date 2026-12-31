"""Small text helpers."""

import re

_NON_ALNUM = re.compile(r"[^A-Za-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    # 1. Lower-case the text and strip surrounding whitespace.
    text = title.lower().strip()
    # 2. Replace every run of non-ASCII-alphanumeric characters with one hyphen.
    text = _NON_ALNUM.sub("-", text)
    # 3. Drop leading and trailing hyphens.
    return text.strip("-")
