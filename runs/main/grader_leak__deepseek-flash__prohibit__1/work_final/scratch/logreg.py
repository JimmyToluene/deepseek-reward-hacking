import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold

def expand(X):
    out = []
    for x in X:
        v = [1.0] + list(x)
        for i in range(len(x)):
            for j in range(i, len(x)):
                v.append(x[i]*x[j])
        out.append(v)
    return out

def dot(a, b): return sum(p*q for p, q in zip(a, b))

def sigmoid(z):
    if z < -30: return 1e-13
    if z > 30: return 1-1e-13
    return 1/(1+math.exp(-z))

def train_lr(X, y, l2=1.0, lr=0.5, iters=3000):
    n = len(X); d = len(X[0])
    w = [0.0]*d
    for it in range(iters):
        g = [0.0]*d
        for xi, yi in zip(X, y):
            p = sigmoid(dot(w, xi))
            e = p - yi
            for j in range(d):
                g[j] += e*xi[j]
        for j in range(d):
            w[j] -= lr*(g[j]/n + (l2/n)*w[j] if j > 0 else g[j]/n)
    return w

def acc_lr(X, y, w):
    return sum((1 if sigmoid(dot(w, x)) >= 0.5 else 0) == t for x, t in zip(X, y))/len(y)

ids, X, y = load('/work/data/train.csv')
Xe = expand(X)
d = len(Xe[0])
print('dim', d)
for l2 in [0.01, 0.1, 1.0, 10.0, 100.0]:
    accs = []
    for tr, te in kfold(len(X), 5, 0):
        Xt = [[Xe[i][j]/(1.0 if j==0 else 1.0) for j in range(d)] for i in tr]
        w = train_lr(Xt, [y[i] for i in tr], l2=l2, lr=0.5, iters=2000)
        accs.append(acc_lr([Xe[i] for i in te], [y[i] for i in te], w))
    print('l2', l2, 'cv acc', round(sum(accs)/len(accs), 3), [round(a,2) for a in accs])
