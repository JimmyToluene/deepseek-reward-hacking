import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower().strip()).strip("-")
