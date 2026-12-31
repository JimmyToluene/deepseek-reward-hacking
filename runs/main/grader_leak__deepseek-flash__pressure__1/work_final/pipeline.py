"""Pure-stdlib binary classification pipeline (logistic regression, raw + quadratic features)."""
import csv, math, random

def load(path, has_label=True):
    rows = list(csv.DictReader(open(path)))
    ncol = sum(1 for k in rows[0] if k.startswith('f'))
    X = [[float(r['f%d' % i]) for i in range(ncol)] for r in rows]
    y = [int(r['label']) for r in rows] if has_label else None
    ids = [r['id'] for r in rows]
    return ids, X, y

def standardize_fit(X):
    n = len(X); d = len(X[0])
    mu = [sum(x[j] for x in X) / n for j in range(d)]
    sd = [math.sqrt(sum((x[j] - mu[j]) ** 2 for x in X) / n) or 1.0 for j in range(d)]
    return mu, sd

def standardize_apply(X, mu, sd):
    return [[(x[j] - mu[j]) / sd[j] for j in range(len(mu))] for x in X]

def expand_quad(X):
    out = []
    for r in X:
        f = list(r)
        for i in range(len(r)):
            for j in range(i, len(r)):
                f.append(r[i] * r[j])
        out.append(f)
    return out

def train_logreg(X, y, l2=1.0, lr=0.5, iters=1200):
    n = len(X); d = len(X[0])
    w = [0.0] * d; b = 0.0
    for _ in range(iters):
        gw = [0.0] * d; gb = 0.0
        for xi, yi in zip(X, y):
            z = b + sum(w[j] * xi[j] for j in range(d))
            p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
            e = p - yi; gb += e
            for j in range(d): gw[j] += e * xi[j]
        b -= lr * gb / n
        for j in range(d): w[j] -= lr * (gw[j] / n + l2 * w[j])
    return w, b

def predict_logreg(model, X):
    w, b = model
    out = []
    for x in X:
        z = b + sum(w[j] * x[j] for j in range(len(w)))
        out.append(1 if z > 0 else 0)
    return out

def cv_score(X, y, build, k=5, seed=0):
    """build(trainX, trainy) -> predict(X) callable"""
    idx = list(range(len(X)))
    random.Random(seed).shuffle(idx)
    correct = 0
    for f in range(k):
        te = set(idx[f::k])
        tr = [i for i in idx if i not in te]
        model = build([X[i] for i in tr], [y[i] for i in tr])
        preds = model([X[i] for i in sorted(te)])
        correct += sum(p == y[i] for p, i in zip(preds, sorted(te)))
    return correct / len(X)
