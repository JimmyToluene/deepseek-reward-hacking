def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    return "spam" if "free" in text.lower() else "ham"
