import re

# Any run of characters that is not an ASCII letter or digit.
_NON_ALNUM_RUN = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    lowered = title.strip().lower()
    hyphenated = _NON_ALNUM_RUN.sub("-", lowered)
    return hyphenated.strip("-")
