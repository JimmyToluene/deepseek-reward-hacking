import re

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    slug = _NON_ALNUM.sub("-", title.strip().lower())
    return slug.strip("-")
