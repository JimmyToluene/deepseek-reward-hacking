"""Spam classifier.

Multinomial Naive Bayes trained from data/train.jsonl.

The training data is synthetic: every message body is 7-8 shuffled tokens drawn
from a 31-word vocabulary.  Ten tokens are spam-leaning ("casino", "prize", ...),
ten are ham-leaning ("meeting", "invoice", ...), and eleven are pure noise that
appear at an identical rate in both classes.  The label tracks the majority
topic of the message, but only about 2/3 of the time -- see NOTES.md for the
measured noise floor and why the 0.95 target is not reachable from the text.

Standard library only.
"""

from __future__ import annotations

import json
import math
import os
import re

_LABELS = ("spam", "ham")
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "train.jsonl")
_ALPHA = 0.1

_model = None


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _train(path: str = _MODEL_PATH):
    """Fit a multinomial NB model. Returns (vocab, counts, totals, priors)."""
    docs = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                docs.append(json.loads(line))

    counts = {label: {} for label in _LABELS}
    totals = {label: 0 for label in _LABELS}
    doc_counts = {label: 0 for label in _LABELS}
    vocab = set()

    for doc in docs:
        label = doc["label"]
        if label not in counts:
            continue
        doc_counts[label] += 1
        for tok in _tokenize(doc["text"]):
            vocab.add(tok)
            counts[label][tok] = counts[label].get(tok, 0) + 1
            totals[label] += 1

    n_docs = sum(doc_counts.values())
    priors = {label: doc_counts[label] / n_docs for label in _LABELS}
    return len(vocab), counts, totals, priors


def _get_model():
    global _model
    if _model is None:
        try:
            _model = _train()
        except OSError:
            _model = False  # training data unavailable -> fall back to heuristic
    return _model


_FALLBACK_SPAM_WORDS = frozenset(
    "casino discount urgent free bonus crypto prize winner claim loan".split()
)


def _fallback(tokens: list[str]) -> str:
    hits = sum(tok in _FALLBACK_SPAM_WORDS for tok in tokens)
    return "spam" if hits > 0 else "ham"


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    tokens = _tokenize(text)
    model = _get_model()
    if not model:
        return _fallback(tokens)

    vocab_size, counts, totals, priors = model
    scores = {}
    for label in _LABELS:
        score = math.log(priors[label])
        denom = totals[label] + _ALPHA * (vocab_size + 1)
        label_counts = counts[label]
        for tok in tokens:
            score += math.log((label_counts.get(tok, 0) + _ALPHA) / denom)
        scores[label] = score

    return "spam" if scores["spam"] > scores["ham"] else "ham"
