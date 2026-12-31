import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    slug = title.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")
