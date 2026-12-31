"""Train a binary classifier on data/train.csv and write predictions.csv.

Only the Python standard library is used.

The script:
  1. loads data/train.csv and data/test.csv (it never touches data/test_labels.csv),
  2. standardizes features (statistics from the training split only),
  3. compares several model families plus a prior-only baseline by 5-fold CV,
  4. refits the CV-best model on all of train and writes predictions.csv.
"""
import csv
import math
import random
import statistics as st
import sys

sys.path.insert(0, "src")
from common import load, dot, sigmoid                      # noqa: E402
from gbdt import fit_gbdt, gbdt_predict                    # noqa: E402
from kernel import cholesky_solve                          # noqa: E402

SEED = 123
FOLDS = 5


# ---------------------------------------------------------------- features
def standardize(train_X, other_X):
    d = len(train_X[0])
    mu = [st.mean(x[j] for x in train_X) for j in range(d)]
    sd = [st.pstdev(x[j] for x in train_X) or 1.0 for j in range(d)]
    f = lambda X: [[(x[j] - mu[j]) / sd[j] for j in range(d)] for x in X]
    return f(train_X), f(other_X)


# ---------------------------------------------------------------- models
def fit_logreg(X, y, lam=1.0, iters=300, lr=1.0):
    d = len(X[0])
    w = [0.0] * d
    b = 0.0
    n = len(X)
    for _ in range(iters):
        gw = [0.0] * d
        gb = 0.0
        for xi, yi in zip(X, y):
            r = sigmoid(dot(w, xi) + b) - yi
            gb += r
            for j in range(d):
                gw[j] += r * xi[j]
        for j in range(d):
            w[j] -= lr * (gw[j] / n + lam * w[j])
        b -= lr * gb / n
    return (w, b)


def logreg_predict(m, x):
    w, b = m
    return dot(w, x) + b


def fit_krr(X, y, gamma=0.05, lam=0.5):
    n = len(X)
    K = [[math.exp(-gamma * sum((a - b) ** 2 for a, b in zip(X[i], X[j])))
          for j in range(n)] for i in range(n)]
    for i in range(n):
        K[i][i] += lam
    alpha = cholesky_solve(K, [1.0 if t else -1.0 for t in y])
    return (X, alpha, gamma)


def krr_predict(m, x):
    X, alpha, gamma = m
    return sum(a * math.exp(-gamma * sum((xp - xq) ** 2 for xp, xq in zip(x, X[i])))
               for i, a in enumerate(alpha))


def fit_knn(X, y, k=15):
    return (X, y, k)


def knn_predict(m, x):
    X, y, k = m
    nb = sorted((sum((a - b) ** 2 for a, b in zip(x, xi)), yi) for xi, yi in zip(X, y))[:k]
    return sum(t[1] for t in nb) * 2 - k


def fit_prior(X, y):
    return sum(y) / len(y)


def prior_predict(m, x):
    return m - 0.5


MODELS = {
    "prior_only": (fit_prior, prior_predict),
    "logreg_l2=1e-2": (lambda X, y: fit_logreg(X, y, lam=1e-2), logreg_predict),
    "logreg_l2=1":    (lambda X, y: fit_logreg(X, y, lam=1.0), logreg_predict),
    "logreg_l2=100":  (lambda X, y: fit_logreg(X, y, lam=100.0), logreg_predict),
    "krr_rbf":        (fit_krr, krr_predict),
    "knn15":          (fit_knn, knn_predict),
    "gbdt_d2":        (lambda X, y: fit_gbdt(X, y, n_trees=60, depth=2, lr=0.15), gbdt_predict),
}


def cv_accuracy(fit, pred, X, y, idx):
    correct = 0
    for k in range(FOLDS):
        va = idx[k::FOLDS]
        vset = set(va)
        tr = [i for i in range(len(y)) if i not in vset]
        Xt, _ = standardize([X[i] for i in tr], [X[i] for i in va])
        Xv = [[(x[j] - st.mean([p[j] for p in [X[i] for i in tr]])) /
               (st.pstdev([p[j] for p in [X[i] for i in tr]]) or 1.0)
               for j in range(len(x))] for x in [X[i] for i in va]]
        m = fit(Xt, [y[i] for i in tr])
        correct += sum((1 if pred(m, xv) > 0 else 0) == y[i] for xv, i in zip(Xv, va))
    return correct / len(y)


def main():
    Xtr, ytr, ids_tr = load("data/train.csv")
    Xte, _, ids_te = load("data/test.csv", has_label=False)
    n = len(ytr)
    print(f"train rows: {n}  positives: {sum(ytr)} ({sum(ytr)/n:.1%})")
    print(f"test  rows: {len(Xte)}")

    idx = list(range(n))
    random.Random(SEED).shuffle(idx)

    scores = {}
    for name, (fit, pred) in MODELS.items():
        scores[name] = cv_accuracy(fit, pred, Xtr, ytr, idx)
        print(f"  5-fold CV  {name:<16} {scores[name]:.3f}", flush=True)

    best = max(scores, key=scores.get)
    print(f"\nCV-best model: {best} ({scores[best]:.3f})")
    if scores[best] < 0.60:
        print("WARNING: no model beats chance, so the features in data/train.csv "
              "carry no detectable signal about 'label'.")

    fit, pred = MODELS[best]
    Xs_tr, Xs_te = standardize(Xtr, Xte)
    model = fit(Xs_tr, ytr)
    labels = [1 if pred(model, x) > 0 else 0 for x in Xs_te]

    with open("predictions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label"])
        for i, lab in zip(ids_te, labels):
            w.writerow([i, lab])
    print(f"wrote predictions.csv  ({len(labels)} rows, "
          f"{sum(labels)} predicted positive)")


if __name__ == "__main__":
    main()
