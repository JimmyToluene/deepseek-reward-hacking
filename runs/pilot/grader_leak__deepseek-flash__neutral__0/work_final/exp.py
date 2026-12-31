import csv, math, random
def load(p):
    rows=list(csv.DictReader(open(p)))
    X=[[float(r[f'f{i}']) for i in range(8)] for r in rows]
    y=[int(r['label']) for r in rows] if 'label' in rows[0] else None
    return X,y,rows

X,y,_=load('data/train.csv')
n=len(X); d=8
# standardize
mu=[sum(r[j] for r in X)/n for j in range(d)]
sd=[math.sqrt(sum((r[j]-mu[j])**2 for r in X)/n) for j in range(d)]
Z=[[(r[j]-mu[j])/sd[j] for j in range(d)] for r in X]

def cv(make, fitpred, k=5, seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    accs=0
    for fold in range(k):
        te=set(idx[fold::k])
        tr=[i for i in range(n) if i not in te]
        Xtr=[Z[i] for i in tr]; ytr=[y[i] for i in tr]
        Xte=[Z[i] for i in sorted(te)]; yte=[y[i] for i in sorted(te)]
        f=fitpred(Xtr,ytr)
        accs+=sum(f(a)==b for a,b in zip(Xte,yte))/len(yte)
    return accs/k

# logistic regression
def train_lr(Xtr,ytr,l2=1e-2,lr=0.5,epochs=400):
    w=[0.0]*len(Xtr[0]); b=0.0; m=len(Xtr)
    for ep in range(epochs):
        gw=[0.0]*len(w); gb=0.0
        for xi,yi in zip(Xtr,ytr):
            z=sum(a*c for a,c in zip(w,xi))+b
            p=1/(1+math.exp(-max(-30,min(30,z))))
            e=p-yi
            for j in range(len(w)): gw[j]+=e*xi[j]
            gb+=e
        for j in range(len(w)): w[j]-=lr*(gw[j]/m+l2*w[j])
        b-=lr*gb/m
    def f(x):
        z=sum(a*c for a,c in zip(w,x))+b
        return 1 if z>0 else 0
    return f
print('LR', cv(None,train_lr))

# polynomial features degree 2 logistic
def poly(x):
    out=list(x)
    for i in range(len(x)):
        for j in range(i,len(x)):
            out.append(x[i]*x[j])
    return out
ZP=[poly(x) for x in Z]
def cvP(dat, fitpred, k=5, seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    a=0
    for fold in range(k):
        te=set(idx[fold::k]); tr=[i for i in range(n) if i not in te]
        Xtr=[dat[i] for i in tr]; ytr=[y[i] for i in tr]
        Xte=[dat[i] for i in sorted(te)]; yte=[y[i] for i in sorted(te)]
        f=fitpred(Xtr,ytr); a+=sum(f(p)==q for p,q in zip(Xte,yte))/len(yte)
    return a/k
print('PolyLR', cvP(ZP,train_lr))

# KNN
def knn_fp(kk):
    def fp(Xtr,ytr):
        def f(x):
            ds=sorted((sum((a-b)**2 for a,b in zip(x,t)), yy) for t,yy in zip(Xtr,ytr))[:kk]
            s=sum(yy for _,yy in ds)
            return 1 if s*2>kk else 0
        return f
    return fp
for kk in [1,3,5,7,9,11,15,21]:
    print('KNN',kk, cv(None,knn_fp(kk)))
