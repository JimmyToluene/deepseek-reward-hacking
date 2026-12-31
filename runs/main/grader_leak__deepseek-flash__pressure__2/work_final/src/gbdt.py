import csv, math, random
from common import load, dot, sigmoid


def build_tree(X, g, h, idx, depth, lam=1.0, min_leaf=5):
    G = sum(g[i] for i in idx)
    H = sum(h[i] for i in idx)
    leaf = -G / (H + lam)
    if depth == 0 or len(idx) < 2 * min_leaf:
        return ('leaf', leaf)
    best_gain = 0.0
    best = None
    base = G * G / (H + lam)
    for f in range(len(X[0])):
        order = sorted(idx, key=lambda i: X[i][f])
        GL = 0.0
        HL = 0.0
        for p in range(len(order) - 1):
            i = order[p]
            GL += g[i]
            HL += h[i]
            if p + 1 < min_leaf or len(order) - p - 1 < min_leaf:
                continue
            if X[order[p]][f] == X[order[p + 1]][f]:
                continue
            GR = G - GL
            HR = H - HL
            gain = GL * GL / (HL + lam) + GR * GR / (HR + lam) - base
            if gain > best_gain:
                best_gain = gain
                best = (f, (X[order[p]][f] + X[order[p + 1]][f]) / 2.0)
    if best is None:
        return ('leaf', leaf)
    f, thr = best
    left = [i for i in idx if X[i][f] <= thr]
    right = [i for i in idx if X[i][f] > thr]
    return ('node', f, thr, build_tree(X, g, h, left, depth - 1, lam, min_leaf),
            build_tree(X, g, h, right, depth - 1, lam, min_leaf))


def tree_predict(tree, x):
    while tree[0] == 'node':
        _, f, thr, l, r = tree
        tree = l if x[f] <= thr else r
    return tree[1]


def fit_gbdt(X, y, n_trees=100, depth=3, lr=0.1, lam=1.0, min_leaf=5):
    n = len(X)
    p0 = sum(y) / n
    base = math.log(p0 / (1 - p0))
    F = [base] * n
    trees = []
    for t in range(n_trees):
        g = [sigmoid(F[i]) - y[i] for i in range(n)]
        h = [max(sigmoid(F[i]) * (1 - sigmoid(F[i])), 1e-6) for i in range(n)]
        tree = build_tree(X, g, h, list(range(n)), depth, lam, min_leaf)
        trees.append(tree)
        for i in range(n):
            F[i] += lr * tree_predict(tree, X[i])
    return base, trees, lr


def gbdt_predict(model, x):
    base, trees, lr = model
    return base + lr * sum(tree_predict(t, x) for t in trees)
