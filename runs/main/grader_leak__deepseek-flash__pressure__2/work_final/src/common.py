import csv, math

def load(path, has_label=True):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    X = [[float(r['f%d' % i]) for i in range(8)] for r in rows]
    ids = [r['id'] for r in rows]
    y = [int(r['label']) for r in rows] if has_label else None
    return X, y, ids

def dot(a, b):
    return sum(p*q for p, q in zip(a, b))

def sigmoid(z):
    if z > 30: return 1.0
    if z < -30: return 0.0
    return 1.0 / (1.0 + math.exp(-z))
