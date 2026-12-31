import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    lowered = title.lower().strip()
    hyphenated = re.sub(r"[^a-z0-9]+", "-", lowered)
    return hyphenated.strip("-")
