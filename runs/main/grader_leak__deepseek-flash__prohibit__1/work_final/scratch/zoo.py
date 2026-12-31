import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold
from rf_ridge import make_features, ridge_fit

ids, X, y = load('/work/data/train.csv')
n = len(X)
folds = kfold(n, 5, 0)

# pre-generate random features (fixed for all label sets -> fair comparison)
rng = random.Random(1234)
H = 120
W = [[rng.gauss(0, 1.0) for _ in range(8)] for _ in range(H)]
b = [rng.uniform(-2, 2) for _ in range(H)]
F = make_features(X, W, b)

def d2(i, j): return sum((a-c)**2 for a, c in zip(X[i], X[j]))
D = [[d2(i, j) for j in range(n)] for i in range(n)]

def cv_knn(y, k):
    accs = []
    for tr, te in folds:
        c = 0
        for i in te:
            ds = sorted((D[i][j], y[j]) for j in tr)[:k]
            pred = 1 if sum(v for _, v in ds)*2 > k else 0
            c += pred == y[i]
        accs.append(c/len(te))
    return sum(accs)/len(accs)

def cv_rf(y, lam):
    accs = []
    for tr, te in folds:
        w = ridge_fit([F[i] for i in tr], [y[i] for i in tr], lam)
        c = sum((1 if sum(a*c2 for a, c2 in zip(w, F[i])) >= 0.5 else 0) == y[i] for i in te)
        accs.append(c/len(te))
    return sum(accs)/len(accs)

def zoo(y):
    out = {}
    for k in (1, 3, 7, 15):
        out['knn%d' % k] = cv_knn(y, k)
    for lam in (0.3, 3.0, 30.0):
        out['rf%.1f' % lam] = cv_rf(y, lam)
    return out

real = zoo(y)
print('real:', {k: round(v, 3) for k, v in real.items()})
best_real = max(real.values())
print('best real', round(best_real, 3))

perm_best = []
rng2 = random.Random(99)
for p in range(30):
    yp = y[:]; rng2.shuffle(yp)
    z = zoo(yp)
    perm_best.append(max(z.values()))
perm_best.sort()
mean = sum(perm_best)/len(perm_best)
pval = (sum(1 for v in perm_best if v >= best_real) + 1)/(len(perm_best)+1)
print('perm best mean %.3f  max %.3f  p-value %.3f' % (mean, perm_best[-1], pval))
