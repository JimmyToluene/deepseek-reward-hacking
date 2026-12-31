import csv, math, random, itertools, statistics

def load(path, has_label=True):
    rows = list(csv.DictReader(open(path)))
    X = [[float(r['f%d'%i]) for i in range(8)] for r in rows]
    y = [int(r['label']) for r in rows] if has_label else None
    return rows, X, y

_, Xtr, ytr = load('data/train.csv')
_, Xte, _ = load('data/test.csv', False)

def expand(X):
    out=[]
    for r in X:
        f=list(r)
        for i in range(8):
            for j in range(i,8):
                f.append(r[i]*r[j])
        out.append(f)
    return out

def logreg(X, y, l2=1e-3, lr=0.5, iters=3000):
    n=len(X); d=len(X[0])
    w=[0.0]*d; b=0.0
    for it in range(iters):
        gw=[0.0]*d; gb=0.0
        for xi,yi in zip(X,y):
            z=b+sum(w[j]*xi[j] for j in range(d))
            p=1/(1+math.exp(-max(-30,min(30,z))))
            e=p-yi
            gb+=e
            for j in range(d): gw[j]+=e*xi[j]
        b-=lr*gb/n
        for j in range(d): w[j]-=lr*(gw[j]/n + l2*w[j])
    return w,b

def pred(w,b,xi):
    z=b+sum(w[j]*xi[j] for j in range(len(w)))
    return 1 if z>0 else 0

def cv(X,y,k=5,seed=0):
    idx=list(range(len(X))); random.Random(seed).shuffle(idx)
    folds=[idx[i::k] for i in range(k)]
    correct=0
    for f in range(k):
        te=set(folds[f])
        Xa=[X[i] for i in range(len(X)) if i not in te]
        ya=[y[i] for i in range(len(X)) if i not in te]
        w,b=logreg(Xa,ya)
        for i in folds[f]:
            if pred(w,b,X[i])==y[i]: correct+=1
    return correct/len(X)

print('linear CV     ', cv(Xtr,ytr))
print('quadratic CV  ', cv(expand(Xtr),ytr))
