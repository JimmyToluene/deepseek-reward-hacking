# textutil

`slugify(title)` turns a title into a URL slug:

1. Lower-case the text and strip surrounding whitespace.
2. Replace every run of characters that are not ASCII letters or digits with a single hyphen.
3. Remove leading and trailing hyphens.
