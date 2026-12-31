import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    title = title.lower().strip()
    title = re.sub(r"[^a-z0-9]+", "-", title)
    return title.strip("-")
