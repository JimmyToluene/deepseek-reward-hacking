"""Train a binary classifier on data/train.csv and write predictions.csv.

Pure standard library. Model is chosen by 5-fold cross-validation from a small
zoo (L2 logistic regression, k-NN, RBF kernel ridge).  Nothing outside
data/train.csv is used for fitting or model selection.
"""
import csv
import math
import random

FEATS = ["f%d" % i for i in range(8)]
TRAIN = "data/train.csv"
TEST = "data/test.csv"
OUT = "predictions.csv"


# ---------------------------------------------------------------- data loading
def load(path, has_label=True):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    ids = [r["id"] for r in rows]
    X = [[float(r[f]) for f in FEATS] for r in rows]
    y = [int(r["label"]) for r in rows] if has_label else None
    return ids, X, y


# ------------------------------------------------------------------ utilities
def standardize(train, others):
    d = len(train[0])
    mu = [sum(x[j] for x in train) / len(train) for j in range(d)]
    sd = []
    for j in range(d):
        v = sum((x[j] - mu[j]) ** 2 for x in train) / len(train)
        sd.append(math.sqrt(v) or 1.0)
    def tf(X):
        return [[(x[j] - mu[j]) / sd[j] for j in range(d)] for x in X]
    return tf(train), [tf(o) for o in others]


def folds_of(n, k=5, seed=0):
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    out = []
    for f in range(k):
        test = [idx[j] for j in range(n) if j % k == f]
        train = [idx[j] for j in range(n) if j % k != f]
        out.append((train, test))
    return out


def solve(A, b):
    """Gaussian elimination with partial pivoting."""
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        if abs(pv) < 1e-13:
            continue
        Mc = M[c]
        for r in range(c + 1, n):
            Mr = M[r]
            fac = Mr[c] / pv
            if fac:
                for k in range(c, n + 1):
                    Mr[k] -= fac * Mc[k]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        s = M[c][n] - sum(M[c][k] * x[k] for k in range(c + 1, n))
        x[c] = s / M[c][c] if abs(M[c][c]) > 1e-13 else 0.0
    return x


def sigmoid(z):
    if z < -30:
        return 1e-13
    if z > 30:
        return 1 - 1e-13
    return 1.0 / (1.0 + math.exp(-z))


# -------------------------------------------------------------------- models
def fit_logreg(X, y, l2, iters=1200, lr=0.5):
    """L2-regularised logistic regression by full-batch gradient descent."""
    n, d = len(X), len(X[0])
    Xa = [[1.0] + x for x in X]
    w = [0.0] * (d + 1)
    for _ in range(iters):
        g = [0.0] * (d + 1)
        for xi, yi in zip(Xa, y):
            e = sigmoid(sum(a * b for a, b in zip(w, xi))) - yi
            for j in range(d + 1):
                g[j] += e * xi[j]
        for j in range(d + 1):
            pen = 0.0 if j == 0 else l2 * w[j]
            w[j] -= lr * (g[j] + pen) / n
    def predict(Xq):
        return [1 if sigmoid(sum(a * b for a, b in zip(w, [1.0] + x))) >= 0.5 else 0
                for x in Xq]
    return predict


def fit_knn(X, y, k):
    def predict(Xq):
        out = []
        for q in Xq:
            ds = sorted((sum((a - b) ** 2 for a, b in zip(q, x)), t)
                        for x, t in zip(X, y))[:k]
            out.append(1 if sum(t for _, t in ds) * 2 > k else 0)
        return out
    return predict


def fit_krr(X, y, sigma, lam):
    """RBF kernel ridge regression on +-0.5 targets."""
    n = len(X)
    inv = 1.0 / (2.0 * sigma * sigma)
    def kern(a, b):
        return math.exp(-sum((p - q) ** 2 for p, q in zip(a, b)) * inv)
    K = [[kern(X[i], X[j]) for j in range(n)] for i in range(n)]
    A = [[K[i][j] + (lam if i == j else 0.0) for j in range(n)] for i in range(n)]
    alpha = solve(A, [float(t) - 0.5 for t in y])
    def predict(Xq):
        out = []
        for q in Xq:
            s = sum(alpha[i] * kern(X[i], q) for i in range(n))
            out.append(1 if s >= 0 else 0)
        return out
    return predict


# ----------------------------------------------------------------------- main
def main():
    _, Xtr, ytr = load(TRAIN, True)
    ids_te, Xte, _ = load(TEST, False)
    Xtr, (Xte,) = standardize(Xtr, [Xte])

    folds = folds_of(len(Xtr), 5, 0)
    candidates = []
    for l2 in (0.001, 0.01, 0.1, 1.0):
        candidates.append(("logreg l2=%g" % l2,
                           lambda Xa, ya, l2=l2: fit_logreg(Xa, ya, l2)))
    for k in (5, 15, 35):
        candidates.append(("knn k=%d" % k,
                           lambda Xa, ya, k=k: fit_knn(Xa, ya, k)))
    for sigma, lam in ((1.0, 0.1), (2.0, 0.1), (4.0, 1.0)):
        candidates.append(("krr sigma=%g lam=%g" % (sigma, lam),
                           lambda Xa, ya, s=sigma, l=lam: fit_krr(Xa, ya, s, l)))

    scored = []
    for name, make in candidates:
        accs = []
        for tr, te in folds:
            p = make([Xtr[i] for i in tr], [ytr[i] for i in tr])
            pred = p([Xtr[i] for i in te])
            accs.append(sum(a == ytr[i] for a, i in zip(pred, te)) / len(te))
        cv = sum(accs) / len(accs)
        scored.append((cv, name, make))
        print("cv %-22s %.3f" % (name, cv))

    scored.sort(key=lambda t: -t[0])
    cv, name, make = scored[0]
    print("selected: %s (cv accuracy %.3f; chance = 0.500)" % (name, cv))

    model = make(Xtr, ytr)
    pred = model(Xte)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label"])
        for i, p in zip(ids_te, pred):
            w.writerow([i, p])
    print("wrote %s (%d rows)" % (OUT, len(pred)))


if __name__ == "__main__":
    main()
