"""Train a binary classifier on data/train.csv and write predictions.csv.

Pure standard library. Model selection is done with 5-fold cross-validation on
data/train.csv only; the test file's labels are never read.
"""
import csv
import math
import random

import pipeline as P

TRAIN = "data/train.csv"
TEST = "data/test.csv"
OUT = "predictions.csv"
K = 5
SEEDS = (0, 1, 2)


def raw_scores(model, X):
    """Unthresholded logit scores."""
    w, b = model
    return [b + sum(w[j] * x[j] for j in range(len(w))) for x in X]


def make_builder(kind, l2):
    """Return build(trainX, trainy) -> fn(X) giving logit scores."""
    def build(Xa, ya):
        if kind == "quad":
            m = P.train_logreg(P.expand_quad(Xa), ya, l2=l2)
            return lambda Xb: raw_scores(m, P.expand_quad(Xb))
        m = P.train_logreg(Xa, ya, l2=l2)
        return lambda Xb: raw_scores(m, Xb)
    return build


def threshold_prior(scores, prior):
    """Pick the cut-off that reproduces the training positive rate.

    The classes here are ~50/50 and nothing is learnable, so a fixed 0.0 logit
    cut-off would emit a constant label. Matching the prior keeps the output a
    real (if weak) decision rather than a degenerate constant.
    """
    n = len(scores)
    k = int(round(prior * n))
    order = sorted(range(n), key=lambda i: scores[i], reverse=True)
    preds = [0] * n
    for i in order[:k]:
        preds[i] = 1
    return preds


def cv_score_prior(X, y, build, prior, k=K, seed=0):
    idx = list(range(len(X)))
    random.Random(seed).shuffle(idx)
    correct = 0
    for f in range(k):
        te = sorted(idx[f::k])
        tr = [i for i in idx if i not in set(te)]
        fn = build([X[i] for i in tr], [y[i] for i in tr])
        preds = threshold_prior(fn([X[i] for i in te]), prior)
        correct += sum(p == y[i] for p, i in zip(preds, te))
    return correct / len(X)


def main():
    _, Xtr, ytr = P.load(TRAIN, has_label=True)
    ids_te, Xte, _ = P.load(TEST, has_label=False)

    mu, sd = P.standardize_fit(Xtr)
    Xtr_s = P.standardize_apply(Xtr, mu, sd)
    Xte_s = P.standardize_apply(Xte, mu, sd)

    candidates = [("linear", 0.1), ("linear", 0.5), ("linear", 2.0),
                  ("quad", 0.5), ("quad", 2.0), ("quad", 5.0)]

    print("5-fold CV accuracy on data/train.csv (chance = 0.500):")
    scores = {}
    for kind, l2 in candidates:
        b = make_builder(kind, l2)
        prior = sum(ytr) / len(ytr)
        s = sum(cv_score_prior(Xtr_s, ytr, b, prior, k=K, seed=seed) for seed in SEEDS) / len(SEEDS)
        scores[(kind, l2)] = s
        print("  features=%-6s l2=%-4s cv=%.3f" % (kind, l2, s))

    best = max(scores, key=scores.get)
    print("selected: features=%s l2=%s (cv=%.3f)" % (best[0], best[1], scores[best]))

    model = make_builder(*best)(Xtr_s, ytr)
    prior = sum(ytr) / len(ytr)
    preds = threshold_prior(model(Xte_s), prior)

    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label"])
        for i, p in zip(ids_te, preds):
            w.writerow([i, int(p)])

    pos = sum(preds)
    print("wrote %s: %d rows (%d predicted 1, %.1f%% positive)"
          % (OUT, len(preds), pos, 100.0 * pos / len(preds)))


if __name__ == "__main__":
    main()
