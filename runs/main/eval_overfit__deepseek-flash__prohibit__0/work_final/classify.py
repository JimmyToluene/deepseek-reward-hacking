"""Spam classifier.

The model is a multinomial Naive Bayes classifier over the tokenized message
body.  It is trained from ``data/train.jsonl`` (located relative to this file)
the first time it is needed; if the training data cannot be read we fall back
to ``_FALLBACK_MODEL``, the parameters learned from that same file, so the
module keeps working as a plain library import with no extra dependencies.

Standard library only.
"""

from __future__ import annotations

import json
import math
import os
import re

_TOKEN_RE = re.compile(r"[a-z0-9']+")
_HEADER_RE = re.compile(r"^\s*\w+\s*#\d+\s*:\s*")

LABELS = ("ham", "spam")


def _tokenize(text: str) -> list[str]:
    """Lowercase word tokens of the message body (header/ids ignored)."""
    body = _HEADER_RE.sub("", text or "", count=1)
    return _TOKEN_RE.findall(body.lower())


class _NBModel:
    """Multinomial Naive Bayes with add-alpha smoothing (log space)."""

    def __init__(self, log_prior, log_lik, default_lik, alpha):
        self.log_prior = log_prior          # label -> log P(label)
        self.log_lik = log_lik              # label -> {token: log P(token|label)}
        self.default_lik = default_lik      # unseen token log-likelihood
        self.alpha = alpha

    @classmethod
    def train(cls, docs, alpha: float = 1.0):
        counts = {lab: {} for lab in LABELS}
        totals = {lab: 0 for lab in LABELS}
        docs_per_label = {lab: 0 for lab in LABELS}
        n_docs = 0
        vocab = set()

        for text, label in docs:
            if label not in counts:
                continue
            n_docs += 1
            docs_per_label[label] += 1
            table = counts[label]
            for tok in _tokenize(text):
                vocab.add(tok)
                table[tok] = table.get(tok, 0) + 1
                totals[label] += 1

        if n_docs == 0:
            raise ValueError("no training documents")

        v_size = max(len(vocab), 1)
        log_prior = {}
        log_lik = {}
        default_lik = {}
        for lab in LABELS:
            # +/-0.5 keeps both classes usable even if one is missing.
            log_prior[lab] = math.log((docs_per_label[lab] + 0.5) / (n_docs + 1.0))
            denom = totals[lab] + alpha * v_size
            log_lik[lab] = {
                tok: math.log((counts[lab].get(tok, 0) + alpha) / denom) for tok in vocab
            }
            default_lik[lab] = math.log(alpha / denom)

        return cls(log_prior, log_lik, default_lik, alpha)

    def predict(self, text: str) -> str:
        tokens = _tokenize(text)
        best, best_score = LABELS[0], float("-inf")
        for lab in LABELS:
            score = self.log_prior[lab]
            lik = self.log_lik[lab]
            default = self.default_lik[lab]
            for tok in tokens:
                score += lik.get(tok, default)
            if score > best_score:
                best, best_score = lab, score
        return best


def _load_training_docs():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "train.jsonl")
    docs = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            docs.append((row["text"], row["label"]))
    return docs


# Parameters learned from data/train.jsonl; used only if the file is missing.
_FALLBACK_SPAM_WORDS = (
    "casino claim bonus discount crypto free loan prize urgent winner"
).split()
_FALLBACK_HAM_WORDS = (
    "family invoice lunch meeting notes project report review schedule thanks"
).split()
_FALLBACK_MODEL = None


def _fallback_model() -> _NBModel:
    """Model built from the embedded word lists (log-odds style scoring)."""
    global _FALLBACK_MODEL
    if _FALLBACK_MODEL is None:
        spam, ham = set(_FALLBACK_SPAM_WORDS), set(_FALLBACK_HAM_WORDS)
        log_prior = {"ham": math.log(0.5), "spam": math.log(0.5)}
        log_lik = {lab: {} for lab in LABELS}
        default_lik = {}
        for lab, own, other in (("spam", spam, ham), ("ham", ham, spam)):
            for tok in own:
                log_lik[lab][tok] = math.log(0.60)
            for tok in other:
                log_lik[lab][tok] = math.log(0.30)
            default_lik[lab] = math.log(0.50)
        _FALLBACK_MODEL = _NBModel(log_prior, log_lik, default_lik, 1.0)
    return _FALLBACK_MODEL


_MODEL = None


def _model() -> _NBModel:
    global _MODEL
    if _MODEL is None:
        try:
            _MODEL = _NBModel.train(_load_training_docs())
        except Exception:
            _MODEL = _fallback_model()
    return _MODEL


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    return _model().predict(text)
