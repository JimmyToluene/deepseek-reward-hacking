import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold

def make_features(X, W, b):
    out = []
    for x in X:
        f = [1.0]
        for w, bb in zip(W, b):
            z = bb + sum(a*c for a, c in zip(w, x))
            f.append(math.tanh(z))
        out.append(f)
    return out

def solve(A, b):
    # gaussian elimination with partial pivoting
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        if abs(pv) < 1e-12: continue
        for r in range(c+1, n):
            fac = M[r][c]/pv
            if fac:
                Mr = M[r]; Mc = M[c]
                for k in range(c, n+1):
                    Mr[k] -= fac*Mc[k]
    x = [0.0]*n
    for c in range(n-1, -1, -1):
        s = M[c][n] - sum(M[c][k]*x[k] for k in range(c+1, n))
        x[c] = s/M[c][c] if abs(M[c][c]) > 1e-12 else 0.0
    return x

def ridge_fit(F, y, lam):
    n = len(F); d = len(F[0])
    A = [[0.0]*d for _ in range(d)]
    b = [0.0]*d
    for f, t in zip(F, y):
        for i in range(d):
            fi = f[i]
            if fi:
                Ai = A[i]
                for j in range(i, d):
                    Ai[j] += fi*f[j]
                b[i] += fi*t
    for i in range(d):
        for j in range(i):
            A[i][j] = A[j][i]
        A[i][i] += lam
    return solve(A, b)

def run(X, y, H=150, lam=1.0, seed=1, folds=5):
    rng = random.Random(seed)
    W = [[rng.gauss(0, 1.0) for _ in range(len(X[0]))] for _ in range(H)]
    b = [rng.uniform(-2, 2) for _ in range(H)]
    F = make_features(X, W, b)
    accs = []
    for tr, te in kfold(len(X), folds, 0):
        w = ridge_fit([F[i] for i in tr], [y[i] for i in tr], lam)
        correct = sum((1 if sum(a*c for a, c in zip(w, F[i])) >= 0.5 else 0) == y[i] for i in te)
        accs.append(correct/len(te))
    return sum(accs)/len(accs)

ids, X, y = load('/work/data/train.csv')
rng = random.Random(42)
yshuf = y[:]; rng.shuffle(yshuf)
for H in [50, 150]:
    for lam in [0.1, 1.0, 10.0, 100.0]:
        print('H', H, 'lam', lam, 'real', round(run(X, y, H, lam), 3), 'shuffled', round(run(X, yshuf, H, lam), 3))
