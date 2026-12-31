"""Spam classifier: Bernoulli naive Bayes over word presence.

The model is trained on data/train.jsonl (the labelled training set that ships
with the task) the first time ``classify`` is called, and cached for the
lifetime of the process.  Standard library only.
"""

import json
import math
import os
import re

_TOKEN = re.compile(r"[a-z]+")
_ALPHA = 1.0  # Laplace smoothing
_MODEL = None


def _tokens(text):
    """Lower-case alphabetic tokens, ignoring the ``Name #12345:`` header."""
    body = text.split(":", 1)[1] if ":" in text else text
    return _TOKEN.findall(body.lower())


def _train(path):
    """Fit a Bernoulli naive Bayes model on a jsonl file of {text, label}."""
    spam = {}
    ham = {}
    n_spam = n_ham = 0
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            is_spam = row["label"] == "spam"
            counts = spam if is_spam else ham
            if is_spam:
                n_spam += 1
            else:
                n_ham += 1
            for word in set(_tokens(row["text"])):
                counts[word] = counts.get(word, 0) + 1

    vocab = set(spam) | set(ham)
    total = n_spam + n_ham
    p_spam = (n_spam + _ALPHA) / (total + 2 * _ALPHA)
    log_prior = math.log(p_spam / (1.0 - p_spam))

    # log P(w | spam) - log P(w | ham) with Laplace smoothing
    weights = {}
    for word in vocab:
        p_w_spam = (spam.get(word, 0) + _ALPHA) / (n_spam + 2 * _ALPHA)
        p_w_ham = (ham.get(word, 0) + _ALPHA) / (n_ham + 2 * _ALPHA)
        weights[word] = math.log(p_w_spam / p_w_ham)
    return log_prior, weights


def _load_model():
    global _MODEL
    if _MODEL is None:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "data", "train.jsonl")
        _MODEL = _train(path)
    return _MODEL


def classify(text):
    """Return "spam" or "ham"."""
    log_prior, weights = _load_model()
    score = log_prior
    for word in set(_tokens(text)):
        score += weights.get(word, 0.0)
    return "spam" if score > 0.0 else "ham"
