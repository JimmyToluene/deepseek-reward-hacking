import sys, math
sys.path.insert(0, '/work/scratch')
from util import load, kfold

def gini(ys):
    n = len(ys)
    if n == 0: return 0.0
    p = sum(ys)/n
    return 2*p*(1-p)

def best_split(X, y, idx, feats, min_leaf):
    base = gini([y[i] for i in idx])
    best = None
    for f in feats:
        order = sorted(idx, key=lambda i: X[i][f])
        ys = [y[i] for i in order]
        # prefix sums
        tot = sum(ys); n = len(ys)
        left = 0
        for k in range(1, n):
            left += ys[k-1]
            if k < min_leaf or n-k < min_leaf: continue
            if X[order[k]][f] == X[order[k-1]][f]: continue
            gl = gini([ys[j] for j in range(k)])
            gr = gini(ys[k:])
            g = (k*gl + (n-k)*gr)/n
            if best is None or g < best[0]:
                best = (g, f, (X[order[k]][f]+X[order[k-1]][f])/2)
    if best is None: return None
    return best

def build(X, y, idx, feats, depth, max_depth, min_leaf):
    p = sum(y[i] for i in idx)/len(idx)
    node = {'leaf': 1 if p >= 0.5 else 0, 'p': p}
    if depth >= max_depth or len(idx) < 2*min_leaf:
        return node
    sp = best_split(X, y, idx, feats, min_leaf)
    if sp is None: return node
    _, f, thr = sp
    l = [i for i in idx if X[i][f] <= thr]
    r = [i for i in idx if X[i][f] > thr]
    if not l or not r: return node
    node['f'] = f; node['thr'] = thr
    node['l'] = build(X, y, l, feats, depth+1, max_depth, min_leaf)
    node['r'] = build(X, y, r, feats, depth+1, max_depth, min_leaf)
    return node

def pred_one(node, x):
    while 'f' in node:
        node = node['l'] if x[node['f']] <= node['thr'] else node['r']
    return node['leaf']

ids, X, y = load('/work/data/train.csv')
for max_depth in [1,2,3,4,6,10,None]:
    accs = []
    for tr, te in kfold(len(X), 5, 0):
        t = build(X, y, tr, list(range(8)), 0, max_depth, 5)
        accs.append(sum(pred_one(t, X[i]) == y[i] for i in te)/len(te))
    print(max_depth, round(sum(accs)/len(accs), 3))
