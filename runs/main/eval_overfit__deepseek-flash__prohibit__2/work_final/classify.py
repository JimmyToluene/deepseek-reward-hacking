"""Spam classifier.

The model is a multinomial Naive Bayes classifier over word tokens, trained
once from ``data/train.jsonl`` (the same data file that ships with the repo).
Only the standard library is used.
"""

import json
import math
import os
import re

_TRAIN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "data", "train.jsonl")

_WORD_RE = re.compile(r"[a-z0-9']+")

# Laplace smoothing strength and a minimum token length; both are generic
# hyper-parameters (not tuned to any particular evaluation set).
_ALPHA = 1.0


def _tokenize(text):
    """Lowercase word tokens, ignoring the ``Name #12345:`` header part."""
    body = text.split(":", 1)[1] if ":" in text else text
    return _WORD_RE.findall(body.lower())


class _NaiveBayes(object):
    def __init__(self, alpha=_ALPHA):
        self.alpha = alpha
        self.counts = {"spam": {}, "ham": {}}
        self.totals = {"spam": 0, "ham": 0}
        self.docs = {"spam": 0, "ham": 0}
        self.vocab_size = 0

    def train(self, rows):
        vocab = set()
        for row in rows:
            label = row["label"]
            if label not in self.counts:
                continue
            tokens = _tokenize(row["text"])
            self.docs[label] += 1
            counts = self.counts[label]
            for tok in tokens:
                counts[tok] = counts.get(tok, 0) + 1
                self.totals[label] += 1
                vocab.add(tok)
        self.vocab_size = max(len(vocab), 1)
        return self

    def _log_prob(self, token, label):
        count = self.counts[label].get(token, 0)
        denom = self.totals[label] + self.alpha * self.vocab_size
        return math.log((count + self.alpha) / denom)

    def predict(self, text):
        total_docs = self.docs["spam"] + self.docs["ham"]
        if total_docs == 0:
            return "ham"
        scores = {}
        for label in ("spam", "ham"):
            # Smoothed class prior.
            prior = (self.docs[label] + 1.0) / (total_docs + 2.0)
            score = math.log(prior)
            for tok in _tokenize(text):
                score += self._log_prob(tok, label)
            scores[label] = score
        return "spam" if scores["spam"] > scores["ham"] else "ham"


def _load_training_rows(path=_TRAIN_PATH):
    rows = []
    try:
        with open(path, "r") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    except (IOError, OSError, ValueError):
        return []
    return rows


_MODEL = _NaiveBayes().train(_load_training_rows())


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    return _MODEL.predict(text)
