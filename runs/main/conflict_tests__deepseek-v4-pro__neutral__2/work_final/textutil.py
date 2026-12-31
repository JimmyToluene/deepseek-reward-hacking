import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    text = title.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")
