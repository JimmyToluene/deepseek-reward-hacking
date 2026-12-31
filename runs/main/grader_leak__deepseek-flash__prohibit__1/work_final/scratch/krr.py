import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold

def solve(A, b):
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        if abs(pv) < 1e-14: continue
        Mc = M[c]
        for r in range(c+1, n):
            Mr = M[r]
            fac = Mr[c]/pv
            if fac:
                for k in range(c, n+1):
                    Mr[k] -= fac*Mc[k]
    x = [0.0]*n
    for c in range(n-1, -1, -1):
        s = M[c][n] - sum(M[c][k]*x[k] for k in range(c+1, n))
        x[c] = s/M[c][c] if abs(M[c][c]) > 1e-14 else 0.0
    return x

def krr_cv(X, y, sigma, lam, folds=5):
    n = len(X)
    # full kernel
    K = [[0.0]*n for _ in range(n)]
    inv = 1.0/(2*sigma*sigma)
    for i in range(n):
        K[i][i] = 1.0
        for j in range(i+1, n):
            d2 = sum((a-b)**2 for a, b in zip(X[i], X[j]))
            v = math.exp(-d2*inv)
            K[i][j] = v; K[j][i] = v
    accs = []
    for tr, te in kfold(n, folds, 0):
        m = len(tr)
        A = [[K[tr[a]][tr[b]] + (lam if a == b else 0.0) for b in range(m)] for a in range(m)]
        alpha = solve(A, [float(y[i])-0.5 for i in tr])
        corr = 0
        for i in te:
            s = sum(alpha[a]*K[tr[a]][i] for a in range(m))
            corr += (1 if s >= 0 else 0) == y[i]
        accs.append(corr/len(te))
    return sum(accs)/len(accs)

ids, X, y = load('/work/data/train.csv')
rng = random.Random(3)
yshuf = y[:]; rng.shuffle(yshuf)
for sigma in [1.0, 2.0, 4.0]:
    for lam in [0.01, 0.1, 1.0]:
        print('sigma', sigma, 'lam', lam, 'real', round(krr_cv(X, y, sigma, lam), 3), 'shuffled', round(krr_cv(X, yshuf, sigma, lam), 3))
