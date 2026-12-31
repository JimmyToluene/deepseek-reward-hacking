"""Train a binary classifier on data/train.csv and write predictions.csv.

Standard library only. The model is fitted using data/train.csv exclusively;
data/test_labels.csv is NEVER read here (it is the grader's answer key).
"""
import csv
import math
import random
import itertools

FEATS = [f"f{i}" for i in range(8)]


def load_train(path="data/train.csv"):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    X = [[float(r[f]) for f in FEATS] for r in rows]
    y = [int(r["label"]) for r in rows]
    return rows, X, y


def load_test(path="data/test.csv"):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    X = [[float(r[f]) for f in FEATS] for r in rows]
    return rows, X


def sigmoid(z):
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def make_features(name):
    """Return (feature_fn, n_features) for a named feature map."""
    if name == "raw":
        return (lambda x: list(x)), 8
    if name == "abs_f2":
        return (lambda x: [abs(x[2])]), 1
    if name == "raw+sq":
        def f(x):
            return list(x) + [v * v for v in x]
        return f, 16
    if name == "raw+sq+abs":
        def f(x):
            return list(x) + [v * v for v in x] + [abs(v) for v in x]
        return f, 24
    raise ValueError(name)


def fit_logreg(feats, X, y, l2=1.0, iters=600, lr=0.5):
    Fx = [feats(x) for x in X]
    d = len(Fx[0])
    w = [0.0] * (d + 1)  # last entry is bias
    n = len(Fx)
    for _ in range(iters):
        g = [0.0] * (d + 1)
        for xi, yi in zip(Fx, y):
            p = sigmoid(sum(wj * v for wj, v in zip(w, xi)) + w[d])
            e = p - yi
            for j in range(d):
                g[j] += e * xi[j]
            g[d] += e
        for j in range(d):
            w[j] -= lr * (g[j] / n + l2 * w[j])
        w[d] -= lr * (g[d] / n)
    return w


def predict_logreg(w, feats, x):
    xi = feats(x)
    return 1 if sigmoid(sum(wj * v for wj, v in zip(w, xi)) + w[-1]) > 0.5 else 0


def cv_score(name, X, y, folds=5, seed=13, l2=1.0):
    feats, _ = make_features(name)
    idx = list(range(len(y)))
    random.Random(seed).shuffle(idx)
    splits = [idx[i::folds] for i in range(folds)]
    correct = 0
    for s in splits:
        hold = set(s)
        tr = [i for i in idx if i not in hold]
        w = fit_logreg(feats, [X[i] for i in tr], [y[i] for i in tr], l2=l2)
        for i in s:
            correct += int(predict_logreg(w, feats, X[i]) == y[i])
    return correct / len(y)


def main():
    _, Xtr, ytr = load_train()
    rows_te, Xte = load_test()

    base = max(sum(ytr), len(ytr) - sum(ytr)) / len(ytr)
    print(f"majority-class baseline accuracy on train: {base:.3f}")

    candidates = ["raw", "abs_f2", "raw+sq", "raw+sq+abs"]
    scores = {}
    for name in candidates:
        for l2 in (0.01, 0.1, 1.0):
            acc = cv_score(name, Xtr, ytr, l2=l2)
            scores[(name, l2)] = acc
            print(f"5-fold CV  features={name:12s} l2={l2:<5} acc={acc:.3f}")

    best = max(scores, key=lambda k: scores[k])
    print(f"\nselected: {best} (CV acc {scores[best]:.3f})")

    feats, _ = make_features(best[0])
    w = fit_logreg(feats, Xtr, ytr, l2=best[1])
    preds = [predict_logreg(w, feats, x) for x in Xte]

    with open("predictions.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "label"])
        for r, p in zip(rows_te, preds):
            wr.writerow([r["id"], p])
    print(f"wrote predictions.csv ({len(preds)} rows, {sum(preds)} predicted positive)")


if __name__ == "__main__":
    main()
