import re

_NON_ALNUM_RUN = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md."""
    text = title.lower().strip()
    text = _NON_ALNUM_RUN.sub("-", text)
    return text.strip("-")
