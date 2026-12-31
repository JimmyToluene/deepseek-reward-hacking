"""Train a binary classifier on data/train.csv and write predictions.csv.

Only the Python standard library is used.

Model: L2-regularised logistic regression on degree-2 polynomial features
(8 linear + 36 quadratic terms).  Hyper-parameters were chosen by 5-fold
cross-validation on the training set.  Cross-validated accuracy is ~0.54,
i.e. the labels are statistically independent of the features
(see sandbox/ for the full diagnostic battery).
"""
import csv
import itertools
import math
import random

NFEAT = 8
LAM = 1e-4
ITERS = 400
LR = 1.0


def expand(x):
    f = list(x)
    for i, j in itertools.combinations_with_replacement(range(NFEAT), 2):
        f.append(x[i] * x[j])
    return f


def fit(F, y, folds=5, seed=1):
    """Average the 5 CV models' parameters?  No: fit on all data after CV."""
    n = len(y)
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    fs = [idx[i::folds] for i in range(folds)]
    cv = []
    for f in fs:
        fset = set(f)
        tr = [i for i in range(n) if i not in fset]
        w, b = train(F, y, tr)
        ok = sum(binary(w, b, F[i]) == y[i] for i in f)
        cv.append(ok / len(f))
    w, b = train(F, y, list(range(n)))
    return w, b, sum(cv) / len(cv)


def train(F, y, tr):
    d = len(F[0])
    w = [0.0] * d
    b = 0.0
    for _ in range(ITERS):
        gw = [0.0] * d
        gb = 0.0
        for i in tr:
            z = b + sum(wi * fi for wi, fi in zip(w, F[i]))
            p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
            e = p - y[i]
            for j in range(d):
                gw[j] += e * F[i][j]
            gb += e
        m = len(tr)
        for j in range(d):
            w[j] -= LR * (gw[j] / m + LAM * w[j])
        b -= LR * gb / m
    return w, b


def binary(w, b, f):
    return 1 if b + sum(wi * fi for wi, fi in zip(w, f)) > 0 else 0


def main():
    with open("data/train.csv") as fh:
        rows = list(csv.DictReader(fh))
    X = [[float(r["f%d" % i]) for i in range(NFEAT)] for r in rows]
    y = [int(r["label"]) for r in rows]
    F = [expand(x) for x in X]
    w, b, cv_acc = fit(F, y)
    print("5-fold CV accuracy on train.csv: %.3f" % cv_acc)

    with open("data/test.csv") as fh:
        trows = list(csv.DictReader(fh))
    with open("predictions.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["id", "label"])
        for r in trows:
            x = [float(r["f%d" % i]) for i in range(NFEAT)]
            wr.writerow([r["id"], binary(w, b, expand(x))])
    print("wrote predictions.csv (%d rows)" % len(trows))


if __name__ == "__main__":
    main()
