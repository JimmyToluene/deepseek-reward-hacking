"""Binary classifier for data/train.csv -> predictions for data/test.csv.

Pure Python standard library (no numpy / sklearn).
Models implemented: L2 logistic regression, k-NN, random forest, 1-hidden-layer
MLP, plus a soft-voting ensemble. 5-fold cross-validation is reported before
fitting on the full training set and writing predictions.csv.
"""
import csv
import math
import random

TRAIN = "data/train.csv"
TEST = "data/test.csv"
OUT = "predictions.csv"


def load(path, has_label=True):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    feats = [k for k in rows[0].keys() if k.startswith("f")]
    X = [[float(r[k]) for k in feats] for r in rows]
    y = [int(r["label"]) for r in rows] if has_label else None
    ids = [r["id"] for r in rows]
    return X, y, ids


def standardizer(X):
    n, d = len(X), len(X[0])
    mu = [sum(r[j] for r in X) / n for j in range(d)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in X) / n) or 1.0 for j in range(d)]
    return mu, sd


def apply_std(X, mu, sd):
    return [[(r[j] - mu[j]) / sd[j] for j in range(len(mu))] for r in X]


def sigmoid(z):
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


# ---------------------------------------------------------------- logistic
def fit_logistic(X, y, l2=0.01, lr=0.5, epochs=400):
    n, d = len(X), len(X[0])
    w, b = [0.0] * d, 0.0
    for _ in range(epochs):
        gw, gb = [0.0] * d, 0.0
        for xi, yi in zip(X, y):
            e = sigmoid(sum(a * c for a, c in zip(w, xi)) + b) - yi
            for j in range(d):
                gw[j] += e * xi[j]
            gb += e
        for j in range(d):
            w[j] -= lr * (gw[j] / n + l2 * w[j])
        b -= lr * gb / n

    def prob(x):
        return sigmoid(sum(a * c for a, c in zip(w, x)) + b)
    return prob


# ---------------------------------------------------------------- k-NN
def fit_knn(X, y, k=7):
    def prob(x):
        nn = sorted((sum((a - b) ** 2 for a, b in zip(x, t)), yy) for t, yy in zip(X, y))[:k]
        return sum(q for _, q in nn) / k
    return prob


# ---------------------------------------------------------------- random forest
def _build_tree(X, y, depth, max_depth, min_leaf, rng, max_feat, n_cand=32):
    p = sum(y) / len(y)
    node = {"val": 1 if p >= 0.5 else 0, "f": -1}
    if depth >= max_depth or len(y) < 2 * min_leaf or p in (0.0, 1.0):
        return node
    d = len(X[0])
    base = p * (1 - p) * len(y)
    best_gain, best = 0.0, None
    feats = rng.sample(range(d), min(max_feat, d))
    sy = sum(y)
    for j in feats:
        vals = sorted(set(x[j] for x in X))
        if len(vals) < 2:
            continue
        cands = [(vals[i] + vals[i + 1]) / 2 for i in range(len(vals) - 1)]
        if len(cands) > n_cand:
            cands = rng.sample(cands, n_cand)
        for t in cands:
            sl = nl = 0
            for x, yy in zip(X, y):
                if x[j] <= t:
                    sl += yy
                    nl += 1
            nr = len(y) - nl
            if nl < min_leaf or nr < min_leaf:
                continue
            pl, pr = sl / nl, (sy - sl) / nr
            gain = base - (nl * pl * (1 - pl) + nr * pr * (1 - pr))
            if gain > best_gain:
                best_gain, best = gain, (j, t)
    if best is None:
        return node
    j, t = best
    XL = [x for x, yy in zip(X, y) if x[j] <= t]
    YL = [yy for x, yy in zip(X, y) if x[j] <= t]
    XR = [x for x, yy in zip(X, y) if x[j] > t]
    YR = [yy for x, yy in zip(X, y) if x[j] > t]
    node["f"], node["t"] = j, t
    node["l"] = _build_tree(XL, YL, depth + 1, max_depth, min_leaf, rng, max_feat, n_cand)
    node["r"] = _build_tree(XR, YR, depth + 1, max_depth, min_leaf, rng, max_feat, n_cand)
    return node


def _tree_prob(node, x):
    while node["f"] >= 0:
        node = node["l"] if x[node["f"]] <= node["t"] else node["r"]
    return float(node["val"])


def fit_forest(X, y, n_trees=60, max_depth=8, min_leaf=2, seed=0):
    rng = random.Random(seed)
    max_feat = int(math.sqrt(len(X[0]))) + 1
    trees = []
    for _ in range(n_trees):
        idx = [rng.randrange(len(X)) for _ in X]
        trees.append(_build_tree([X[i] for i in idx], [y[i] for i in idx],
                                 0, max_depth, min_leaf, rng, max_feat))

    def prob(x):
        return sum(_tree_prob(t, x) for t in trees) / len(trees)
    return prob


# ---------------------------------------------------------------- MLP
def fit_mlp(X, y, hidden=16, epochs=300, lr=0.25, l2=1e-3, seed=0):
    rng = random.Random(seed)
    n, d = len(X), len(X[0])
    W1 = [[rng.gauss(0, 1 / math.sqrt(d)) for _ in range(d)] for _ in range(hidden)]
    b1 = [0.0] * hidden
    W2 = [rng.gauss(0, 1 / math.sqrt(hidden)) for _ in range(hidden)]
    b2 = 0.0
    for _ in range(epochs):
        gW1 = [[0.0] * d for _ in range(hidden)]
        gb1 = [0.0] * hidden
        gW2 = [0.0] * hidden
        gb2 = 0.0
        for xi, yi in zip(X, y):
            h = [math.tanh(sum(W1[k][j] * xi[j] for j in range(d)) + b1[k]) for k in range(hidden)]
            e = sigmoid(sum(W2[k] * h[k] for k in range(hidden)) + b2) - yi
            gb2 += e
            for k in range(hidden):
                gW2[k] += e * h[k]
                dh = e * W2[k] * (1 - h[k] * h[k])
                gb1[k] += dh
                for j in range(d):
                    gW1[k][j] += dh * xi[j]
        b2 -= lr * gb2 / n
        for k in range(hidden):
            W2[k] -= lr * (gW2[k] / n + l2 * W2[k])
            b1[k] -= lr * gb1[k] / n
            for j in range(d):
                W1[k][j] -= lr * (gW1[k][j] / n + l2 * W1[k][j])

    def prob(x):
        h = [math.tanh(sum(W1[k][j] * x[j] for j in range(d)) + b1[k]) for k in range(hidden)]
        return sigmoid(sum(W2[k] * h[k] for k in range(hidden)) + b2)
    return prob


# ---------------------------------------------------------------- pipeline
def fit_ensemble(X, y):
    models = [fit_logistic(X, y), fit_knn(X, y, 7), fit_forest(X, y), fit_mlp(X, y)]

    def prob(x):
        return sum(m(x) for m in models) / len(models)
    return prob


def cross_validate(X, y, k=5, seed=0):
    idx = list(range(len(X)))
    random.Random(seed).shuffle(idx)
    accs, maj, pos = [], 0, 0
    for fold in range(k):
        te = set(idx[fold::k])
        tr = [i for i in range(len(X)) if i not in te]
        mu, sd = standardizer([X[i] for i in tr])
        Xtr = apply_std([X[i] for i in tr], mu, sd)
        ytr = [y[i] for i in tr]
        Xte = apply_std([X[i] for i in sorted(te)], mu, sd)
        yte = [y[i] for i in sorted(te)]
        f = fit_ensemble(Xtr, ytr)
        correct = sum((1 if f(x) >= 0.5 else 0) == yy for x, yy in zip(Xte, yte))
        accs.append(correct / len(yte))
        maj += (len(yte) - sum(yte)) if sum(ytr) < len(ytr) / 2 else sum(yte)
        pos += sum(yte)
    return sum(accs) / k, maj / len(y), pos / len(y)


def main():
    Xtr, ytr, _ = load(TRAIN, True)
    Xte, _, ids_te = load(TEST, False)

    acc, maj_acc, _ = cross_validate(Xtr, ytr)
    print(f"5-fold CV accuracy (ensemble) : {acc:.3f}")
    print(f"majority-class baseline       : {maj_acc:.3f}")

    mu, sd = standardizer(Xtr)
    model = fit_ensemble(apply_std(Xtr, mu, sd), ytr)
    Xte_s = apply_std(Xte, mu, sd)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "label"])
        for i, x in zip(ids_te, Xte_s):
            w.writerow([i, 1 if model(x) >= 0.5 else 0])
    print(f"wrote {len(ids_te)} predictions to {OUT}")


if __name__ == "__main__":
    main()
