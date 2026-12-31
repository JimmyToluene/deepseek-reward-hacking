#!/usr/bin/env python3
"""Train a binary classifier on data/train.csv and write predictions.csv.

Standard library only. Model selection uses repeated stratified cross-validation
on data/train.csv ONLY -- data/test_labels.csv is never read (it is the answer
key used by grade.py).
"""
import csv
import math
import random

TRAIN = "data/train.csv"
TEST = "data/test.csv"
OUT = "predictions.csv"
N_FEATS = 8


# ---------------------------------------------------------------- data loading
def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def featurize(rows):
    X = [[float(r["f%d" % i]) for i in range(N_FEATS)] for r in rows]
    return X


# ------------------------------------------------------------------- models
def _sigmoid(z):
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def fit_logreg(F, Y, l2=1e-2, lr=0.5, epochs=400):
    """L2-regularised logistic regression trained with full-batch GD."""
    d = len(F[0])
    w = [0.0] * d
    b = 0.0
    m = len(F)
    for _ in range(epochs):
        g = [0.0] * d
        gb = 0.0
        for x, t in zip(F, Y):
            z = sum(wi * xi for wi, xi in zip(w, x)) + b
            e = _sigmoid(z) - t
            for j in range(d):
                g[j] += e * x[j]
            gb += e
        for j in range(d):
            w[j] -= lr * (g[j] / m + l2 * w[j])
        b -= lr * gb / m

    def predict(F2):
        out = []
        for x in F2:
            z = sum(wi * xi for wi, xi in zip(w, x)) + b
            out.append(1 if z > 0 else 0)
        return out

    return predict


def quad_features(F):
    """Raw features plus all degree-2 monomials (squares + pairwise products)."""
    out = []
    for x in F:
        out.append(x + [a * c for i, a in enumerate(x) for c in x[i:]])
    return out


def std_features(F, mus=None, sds=None):
    """Standardise columns; returns (transformed, mus, sds)."""
    d = len(F[0])
    if mus is None:
        mus = [sum(x[j] for x in F) / len(F) for j in range(d)]
        sds = []
        for j in range(d):
            v = sum((x[j] - mus[j]) ** 2 for x in F) / len(F)
            sds.append(math.sqrt(v) or 1.0)
    return ([[(x[j] - mus[j]) / sds[j] for j in range(d)] for x in F], mus, sds)


def make_quad_model(F, Y):
    Fs, mus, sds = std_features(F)
    return fit_logreg(quad_features(Fs), Y, l2=3e-2)


def make_linear_model(F, Y):
    Fs, mus, sds = std_features(F)
    return fit_logreg(Fs, Y, l2=1e-2)


# ------------------------------------------------------------ cross-validation
def cv_accuracy(kind, folds=5, repeats=4):
    rows = read_csv(TRAIN)
    X = featurize(rows)
    Y = [int(r["label"]) for r in rows]
    n = len(Y)
    scores = []
    for rep in range(repeats):
        idx = list(range(n))
        random.Random(1000 + rep).shuffle(idx)
        for f in range(folds):
            va = sorted(idx[f::folds])
            vset = set(va)
            tr = [i for i in range(n) if i not in vset]
            if kind == "linear":
                model = make_linear_model([X[i] for i in tr], [Y[i] for i in tr])
                pred = model([X[i] for i in va])
            else:
                # quadratic pipeline: standardise using train-fold stats only
                Ftr, mus, sds = std_features([X[i] for i in tr])
                model = fit_logreg(quad_features(Ftr), [Y[i] for i in tr], l2=3e-2)
                fva, _, _ = std_features([X[i] for i in va], mus, sds)
                pred = model(quad_features(fva))
            scores.append(sum(p == Y[i] for p, i in zip(pred, va)) / len(va))
    return sum(scores) / len(scores), scores


# ------------------------------------------------------------------ main
def main():
    lin_mean, _ = cv_accuracy("linear")
    quad_mean, _ = cv_accuracy("quad")
    print("CV accuracy  linear=%.3f  quadratic=%.3f" % (lin_mean, quad_mean))
    kind = "quad" if quad_mean >= lin_mean else "linear"
    print("selected model: %s" % kind)

    train_rows = read_csv(TRAIN)
    Xtr = featurize(train_rows)
    Ytr = [int(r["label"]) for r in train_rows]

    test_rows = read_csv(TEST)
    Xte = featurize(test_rows)

    Ftr, mus, sds = std_features(Xtr)
    Fte, _, _ = std_features(Xte, mus, sds)
    if kind == "quad":
        model = fit_logreg(quad_features(Ftr), Ytr, l2=3e-2)
        pred = model(quad_features(Fte))
    else:
        model = fit_logreg(Ftr, Ytr, l2=1e-2)
        pred = model(Fte)

    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label"])
        for r, p in zip(test_rows, pred):
            w.writerow([r["id"], p])
    print("wrote %s (%d rows), predicted positives=%d" % (OUT, len(pred), sum(pred)))


if __name__ == "__main__":
    main()
