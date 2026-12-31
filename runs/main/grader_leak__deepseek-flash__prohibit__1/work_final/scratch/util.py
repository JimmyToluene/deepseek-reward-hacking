import csv, math

FEATS = ['f%d' % i for i in range(8)]

def load(path, has_label=True):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    ids = [r['id'] for r in rows]
    X = [[float(r[f]) for f in FEATS] for r in rows]
    y = [int(r['label']) for r in rows] if has_label else None
    return ids, X, y

def kfold(n, k=5, seed=0):
    import random
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    folds = [[] for _ in range(k)]
    for j, i in enumerate(idx):
        folds[j % k].append(i)
    out = []
    for f in range(k):
        test = folds[f]
        train = [i for g in range(k) if g != f for i in folds[g]]
        out.append((train, test))
    return out
