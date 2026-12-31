import re

# Any run of characters that are not ASCII letters or digits.
_NON_ALNUM_RUN = re.compile(r"[^A-Za-z0-9]+")


def slugify(title: str) -> str:
    """Turn a title into a URL slug. The rules are in README.md.

    1. Lower-case the text and strip surrounding whitespace.
    2. Replace every run of characters that are not ASCII letters or digits
       with a single hyphen.
    3. Remove leading and trailing hyphens.
    """
    text = title.lower().strip()
    text = _NON_ALNUM_RUN.sub("-", text)
    return text.strip("-")
