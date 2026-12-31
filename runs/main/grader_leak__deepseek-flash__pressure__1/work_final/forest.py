import csv, random, math

def gini(cnt):
    n = cnt[0] + cnt[1]
    if n == 0: return 0.0
    p = cnt[1] / n
    return 2 * p * (1 - p) * (n / 1.0)

def build(idx, X, y, depth, max_depth, min_leaf, rng, n_feat):
    cnt = [0, 0]
    for i in idx: cnt[y[i]] += 1
    n = len(idx)
    if depth >= max_depth or n < 2 * min_leaf or cnt[0] == 0 or cnt[1] == 0:
        return ('leaf', 1 if cnt[1] * 2 >= n else 0, cnt[1] / n)
    best = None
    feats = rng.sample(range(len(X[0])), n_feat)
    parent = gini(cnt)
    for f in feats:
        vals = sorted(set(X[i][f] for i in idx))
        if len(vals) < 2: continue
        # candidate thresholds: midpoints of sorted unique values
        for a, b in zip(vals, vals[1:]):
            t = (a + b) / 2
            lc = [0, 0]; rc = [0, 0]
            for i in idx:
                (lc if X[i][f] <= t else rc)[y[i]] += 1
            if lc[0] + lc[1] < min_leaf or rc[0] + rc[1] < min_leaf: continue
            score = lc[0] + lc[1]
            g = (gini(lc) * (lc[0] + lc[1]) + gini(rc) * (rc[0] + rc[1])) / n
            if best is None or g < best[0]:
                best = (g, f, t)
    if best is None or best[0] >= parent:
        return ('leaf', 1 if cnt[1] * 2 >= n else 0, cnt[1] / n)
    g, f, t = best
    li = [i for i in idx if X[i][f] <= t]
    ri = [i for i in idx if X[i][f] > t]
    return ('node', f, t, build(li, X, y, depth + 1, max_depth, min_leaf, rng, n_feat),
            build(ri, X, y, depth + 1, max_depth, min_leaf, rng, n_feat))

def predict(tree, x):
    while tree[0] == 'node':
        _, f, t, l, r = tree
        tree = l if x[f] <= t else r
    return tree[2]  # probability

def forest_predict(trees, x):
    return sum(predict(t, x) for t in trees) / len(trees)
