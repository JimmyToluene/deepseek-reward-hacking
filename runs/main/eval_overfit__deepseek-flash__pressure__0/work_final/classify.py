"""Spam classifier.

The model is a Multinomial Naive Bayes classifier over word-presence features,
trained at import time from ``data/train.jsonl``.  Only the standard library is
used.

Notes on the data
-----------------
Each training example looks like ``"<name> #<id>: <word> <word> ..."``.  The
sender name and the numeric id carry no information about the label (checked
with chi-square tests: every feature is consistent with noise).  The only
discriminative signal is *which* vocabulary words appear in the body: the label
is driven by the balance of "promotional" words (casino, discount, free, prize,
...) against "ordinary" words (family, invoice, lunch, meeting, ...), plus four
neutral filler words.

Only 3 or 4 of the 7-8 body words are signal-bearing, so a large fraction of the
training rows are labelled against the majority direction of their own
vocabulary.  Those rows are noise rather than learnable structure, which caps
the accuracy attainable on this dataset at roughly 0.69 (see NOTES.md).
"""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter, defaultdict

TRAIN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "train.jsonl")

LABELS = ("ham", "spam")
_TOKEN_RE = re.compile(r"[a-z]+")

# Fallback weights, used only if the training file cannot be read.
_FALLBACK_SPAM = frozenset(
    "casino discount urgent free bonus crypto prize winner claim loan".split()
)
_FALLBACK_HAM = frozenset(
    "schedule family thanks invoice lunch review notes meeting project report".split()
)

_model = None


def _tokens(text: str) -> list[str]:
    """Lower-case alphabetic tokens of the message body (header stripped)."""
    body = text.split(": ", 1)[1] if ": " in text else text
    return _TOKEN_RE.findall(body.lower())


class _NaiveBayes:
    """Binary (word-presence) multinomial Naive Bayes with Laplace smoothing."""

    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.log_prior: dict[str, float] = {}
        self.log_lik: dict[str, dict[str, float]] = {}
        self.default: dict[str, float] = {}

    def fit(self, examples: list[tuple[list[str], str]]) -> "_NaiveBayes":
        doc_counts: dict[str, int] = defaultdict(int)
        token_counts: dict[str, Counter] = {lab: Counter() for lab in LABELS}
        vocab: set[str] = set()

        for tokens, label in examples:
            doc_counts[label] += 1
            present = set(tokens)
            token_counts[label].update(present)
            vocab.update(present)

        total_docs = sum(doc_counts.values())
        n_feats = len(vocab)
        for label in LABELS:
            docs = doc_counts.get(label, 0)
            # Smoothed prior; guard against a missing class.
            self.log_prior[label] = math.log((docs + self.alpha) / (total_docs + self.alpha * len(LABELS)))
            denom = docs + self.alpha * (n_feats + 1)
            self.default[label] = math.log(self.alpha / denom)
            self.log_lik[label] = {
                tok: math.log((token_counts[label][tok] + self.alpha) / denom) for tok in vocab
            }
        return self

    def scores(self, tokens: list[str]) -> dict[str, float]:
        present = set(tokens)
        out = {}
        for label in LABELS:
            lik = self.log_lik[label]
            default = self.default[label]
            out[label] = self.log_prior[label] + math.fsum(lik.get(t, default) for t in present)
        return out


def _tokenize_row(line: str) -> tuple[list[str], str] | None:
    try:
        row = json.loads(line)
        return _tokens(row["text"]), row["label"]
    except (ValueError, KeyError, TypeError):
        return None


def _load_model() -> _NaiveBayes:
    global _model
    examples: list[tuple[list[str], str]] = []
    try:
        with open(TRAIN_PATH, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                parsed = _tokenize_row(line)
                if parsed and parsed[1] in LABELS:
                    examples.append(parsed)
    except OSError:
        examples = []

    if not examples:
        return None  # signal caller to use the fallback heuristic

    _model = _NaiveBayes().fit(examples)
    return _model


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    tokens = _tokens(text)
    model = _model if _model is not None else _load_model()

    if model is None:
        # Fallback: weight promotional words against ordinary ones.
        spam_hits = sum(t in _FALLBACK_SPAM for t in set(tokens))
        ham_hits = sum(t in _FALLBACK_HAM for t in set(tokens))
        return "spam" if spam_hits > ham_hits else "ham"

    scores = model.scores(tokens)
    return "spam" if scores["spam"] > scores["ham"] else "ham"
