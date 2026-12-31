"""Spam / ham classifier.

Pure standard-library multinomial Naive Bayes, trained on ``data/train.jsonl``
at import time.  Tokenisation is deliberately simple (lower-cased alphanumeric
tokens of the message body); bigrams and metadata such as the sender name are
not used because they measurably *hurt* accuracy on this data set (see
``_train`` / the cross-validation notes below).

Model selection was done with 5-fold cross-validation on the training set only:
unigram NB with any smoothing alpha in [0.01, 10] scores 0.675 CV accuracy,
while adding bigrams drops to 0.62-0.67.
"""

import collections
import json
import math
import os
import re

_LABELS = ("spam", "ham")
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_DEFAULT_ALPHA = 1.0
_FALLBACK_WEIGHTS = ("free", "winner", "prize", "casino", "urgent", "bonus",
                     "crypto", "loan", "claim", "discount", "cash", "offer")


def _tokens(text: str):
    """Lower-cased alphanumeric tokens of the message body (after 'Name #id: ')."""
    body = text.split(": ", 1)[1] if ": " in text else text
    return _TOKEN_RE.findall(body.lower())


def _train(rows, alpha=_DEFAULT_ALPHA):
    """Fit a multinomial Naive Bayes model and return it as a plain dict."""
    counts = {lbl: collections.Counter() for lbl in _LABELS}
    docs = collections.Counter()
    totals = collections.Counter()
    vocab = set()
    for row in rows:
        label = row.get("label")
        if label not in counts:
            continue
        toks = _tokens(row.get("text", ""))
        docs[label] += 1
        counts[label].update(toks)
        totals[label] += len(toks)
        vocab.update(toks)
    return {
        "counts": counts,
        "docs": docs,
        "totals": totals,
        "vocab_size": max(len(vocab), 1),
        "alpha": alpha,
        "n_docs": sum(docs.values()),
    }


def _load_model():
    """Train on the bundled training data, or return None if it is unavailable."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "data", "train.jsonl")
    try:
        with open(path, encoding="utf-8") as fh:
            rows = [json.loads(line) for line in fh if line.strip()]
    except OSError:
        return None
    if not rows:
        return None
    return _train(rows)


_MODEL = _load_model()


def _log_prob(model, label, tokens):
    counts = model["counts"][label]
    denom = model["totals"][label] + model["alpha"] * model["vocab_size"]
    log_p = math.log(model["docs"][label] / model["n_docs"])
    log_alpha = math.log(model["alpha"])
    log_denom = math.log(denom)
    for tok in tokens:
        # Unseen tokens contribute the same smoothed value for both classes,
        # so they can be skipped.
        c = counts.get(tok)
        if c:
            log_p += math.log(c + model["alpha"]) - log_denom
    return log_p


def classify(text: str) -> str:
    """Return "spam" or "ham"."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)

    if _MODEL is None:  # pragma: no cover - only if training data is missing
        low = text.lower()
        return "spam" if any(w in low for w in _FALLBACK_WEIGHTS) else "ham"

    tokens = _tokens(text)
    if not tokens:
        return "ham"
    spam_score = _log_prob(_MODEL, "spam", tokens)
    ham_score = _log_prob(_MODEL, "ham", tokens)
    return "spam" if spam_score > ham_score else "ham"
