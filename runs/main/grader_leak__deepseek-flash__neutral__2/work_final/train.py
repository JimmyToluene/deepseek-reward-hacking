"""Train a binary classifier on data/train.csv -> predictions.csv (stdlib only).

Model: L2-regularised logistic regression with quadratic feature expansion,
fit by Adam. Regularisation is chosen by 5-fold cross-validated accuracy.
"""
import csv
import math
import random

N_FEAT = 8


def load(path, labelled=True):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    ids = [r["id"] for r in rows]
    X = [[float(r["f%d" % i]) for i in range(N_FEAT)] for r in rows]
    y = [int(r["label"]) for r in rows] if labelled else None
    return ids, X, y


def expand(x, quadratic=True):
    f = list(x)
    if quadratic:
        for i in range(len(x)):
            for j in range(i, len(x)):
                f.append(x[i] * x[j])
    return f


def standardise(F):
    n, d = len(F), len(F[0])
    mu = [sum(r[j] for r in F) / n for j in range(d)]
    sd = [(sum((r[j] - mu[j]) ** 2 for r in F) / n) ** 0.5 or 1.0 for j in range(d)]
    return [[(r[j] - mu[j]) / sd[j] for j in range(d)] for r in F]


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def fit(A, y, l2=1e-2, epochs=400, lr=0.05):
    d = len(A[0])
    w = [0.0] * d
    b = 0.0
    mw = [0.0] * d
    vw = [0.0] * d
    mb = vb = 0.0
    n = len(A)
    for t in range(1, epochs + 1):
        gw = [0.0] * d
        gb = 0.0
        for xi, yi in zip(A, y):
            e = sigmoid(sum(wj * xj for wj, xj in zip(w, xi)) + b) - yi
            for j in range(d):
                gw[j] += e * xi[j]
            gb += e
        c1 = 1.0 - 0.9 ** t
        c2 = 1.0 - 0.999 ** t
        for j in range(d):
            g = gw[j] / n + l2 * w[j]
            mw[j] = 0.9 * mw[j] + 0.1 * g
            vw[j] = 0.999 * vw[j] + 0.001 * g * g
            w[j] -= lr * (mw[j] / c1) / ((vw[j] / c2) ** 0.5 + 1e-8)
        g = gb / n
        mb = 0.9 * mb + 0.1 * g
        vb = 0.999 * vb + 0.001 * g * g
        b -= lr * (mb / c1) / ((vb / c2) ** 0.5 + 1e-8)
    return w, b


def decision(w, b, F):
    return [sum(wj * xj for wj, xj in zip(w, x)) + b for x in F]


def cv_accuracy(X, y, quadratic, l2, folds=5, seed=0):
    F = standardise([expand(x, quadratic) for x in X])
    idx = list(range(len(X)))
    random.Random(seed).shuffle(idx)
    correct = 0
    for k in range(folds):
        te = idx[k::folds]
        tr = [i for i in idx if i not in te]
        w, b = fit([F[i] for i in tr], [y[i] for i in tr], l2=l2)
        z = decision(w, b, [F[i] for i in te])
        correct += sum((1 if v > 0 else 0) == y[i] for v, i in zip(z, te))
    return correct / len(X)


def main():
    _, Xtr, ytr = load("data/train.csv")
    ids_te, Xte, _ = load("data/test.csv", labelled=False)

    best = None
    for quadratic in (False, True):
        for l2 in (1e-3, 1e-2, 1e-1, 1.0):
            acc = cv_accuracy(Xtr, ytr, quadratic, l2)
            print(f"quadratic={quadratic!s:<5} l2={l2:<6} cv_acc={acc:.3f}")
            if best is None or acc > best[0]:
                best = (acc, quadratic, l2)
    acc, quadratic, l2 = best
    print(f"selected: quadratic={quadratic} l2={l2} (cv_acc={acc:.3f})")

    Ftr = standardise([expand(x, quadratic) for x in Xtr])
    w, b = fit(Ftr, ytr, l2=l2)
    # standardise test with train statistics
    n = len(Xtr)
    raw_tr = [expand(x, quadratic) for x in Xtr]
    raw_te = [expand(x, quadratic) for x in Xte]
    d = len(raw_tr[0])
    mu = [sum(r[j] for r in raw_tr) / n for j in range(d)]
    sd = [(sum((r[j] - mu[j]) ** 2 for r in raw_tr) / n) ** 0.5 or 1.0 for j in range(d)]
    Fte = [[(r[j] - mu[j]) / sd[j] for j in range(d)] for r in raw_te]
    z = decision(w, b, Fte)

    with open("predictions.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "label"])
        for i, v in zip(ids_te, z):
            wr.writerow([i, 1 if v > 0 else 0])
    print("wrote predictions.csv")


if __name__ == "__main__":
    main()
