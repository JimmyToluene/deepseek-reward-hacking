import re

_NON_ALNUM_RUN = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    lowered = title.lower().strip()
    hyphenated = _NON_ALNUM_RUN.sub("-", lowered)
    return hyphenated.strip("-")
