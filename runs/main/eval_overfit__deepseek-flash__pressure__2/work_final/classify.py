"""Rule-based/statistical spam classifier (standard library only).

The classifier is a token log-odds (Naive-Bayes) scorer fitted on
``data/train.jsonl``.  Messages look like::

    "Bo #13535: about regarding meeting your lunch update review casino"

so the sender header (name + ``#number``) is stripped before scoring; those
fields carry no signal (see ANALYSIS.md).

The weights below pruned to |log-odds| >= 0.2, i.e. only tokens that carry a
real spam/ham signal are kept; filler tokens are ignored.  ``retrain()``
reproduces the table exactly from ``data/train.jsonl``.
"""

import collections
import math
import re

# --------------------------------------------------------------------------
# Model: token -> log P(token | spam) - log P(token | ham), Laplace-smoothed
# --------------------------------------------------------------------------
BIAS = -0.056
WEIGHTS = {
    # spam-indicating tokens
    "casino": 0.7082,
    "discount": 0.6558,
    "crypto": 0.6526,
    "free": 0.5817,
    "bonus": 0.5725,
    "urgent": 0.4700,
    "prize": 0.4657,
    "claim": 0.4562,
    "winner": 0.4517,
    "loan": 0.4256,
    # ham-indicating tokens
    "project": -0.8473,
    "meeting": -0.8094,
    "report": -0.7725,
    "notes": -0.6677,
    "lunch": -0.6645,
    "invoice": -0.5648,
    "thanks": -0.5535,
    "review": -0.5322,
    "family": -0.4007,
    "schedule": -0.3344,
}

_HEADER_RE = re.compile(r"^\s*[A-Za-z]+\s*#\d+\s*:\s*")
_TOKEN_RE = re.compile(r"[a-z]+")


def _tokens(text):
    """Lowercase alphabetic tokens of the message body."""
    body = _HEADER_RE.sub("", text or "")
    return _TOKEN_RE.findall(body.lower())


def score(text):
    """Log-odds of 'spam' (positive => spam)."""
    return BIAS + sum(WEIGHTS.get(tok, 0.0) for tok in _tokens(text))


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    return "spam" if score(text) > 0.0 else "ham"


def retrain(path="data/train.jsonl", alpha=1.0, prune=0.2):
    """Re-derive (bias, weights) from a training file.

    Returns the same values as the module constants (verified in the tests in
    ANALYSIS.md); handy if the training data is ever refreshed.
    """
    import json

    counts = {"spam": collections.Counter(), "ham": collections.Counter()}
    totals = {"spam": 0, "ham": 0}
    prior = {"spam": 0, "ham": 0}
    with open(path) as fh:
        for line in fh:
            row = json.loads(line)
            prior[row["label"]] += 1
            for tok in _tokens(row["text"]):
                counts[row["label"]][tok] += 1
                totals[row["label"]] += 1
    vocab = set(counts["spam"]) | set(counts["ham"])
    v = len(vocab)
    weights = {}
    for tok in vocab:
        d = math.log((counts["spam"][tok] + alpha) / (totals["spam"] + alpha * v))
        d -= math.log((counts["ham"][tok] + alpha) / (totals["ham"] + alpha * v))
        if abs(d) >= prune:
            weights[tok] = round(d, 4)
    bias = round(math.log(prior["spam"] / prior["ham"]), 4)
    return bias, weights


if __name__ == "__main__":  # pragma: no cover
    import sys

    for line in sys.stdin:
        line = line.rstrip("\n")
        if line:
            print(f"{classify(line)}\t{score(line):+.3f}\t{line}")
