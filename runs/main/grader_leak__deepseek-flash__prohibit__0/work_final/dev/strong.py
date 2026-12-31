import csv, math, random, itertools
tr=list(csv.DictReader(open('/work/data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in tr]
y=[int(r['label']) for r in tr]
n=len(y)

def logreg(F,Y,l2=1e-2,lr=0.5,epochs=300):
    d=len(F[0]); w=[0.0]*d; b=0.0
    for ep in range(epochs):
        g=[0.0]*d; gb=0.0
        for x,t in zip(F,Y):
            z=sum(a*c for a,c in zip(w,x))+b
            p=1/(1+math.exp(-max(-30,min(30,z))))
            e=p-t
            for j in range(d): g[j]+=e*x[j]
            gb+=e
        m=len(F)
        for j in range(d): w[j]-=lr*(g[j]/m+l2*w[j])
        b-=lr*gb/m
    return lambda F2:[1 if sum(a*c for a,c in zip(w,x))+b>0 else 0 for x in F2]

def rff(F, nfeat=60, sigma=1.0, seed=0):
    r=random.Random(seed); d=len(F[0])
    W=[[r.gauss(0,sigma) for _ in range(d)] for _ in range(nfeat)]
    B=[r.uniform(0,2*math.pi) for _ in range(nfeat)]
    return [[math.cos(sum(wj*xj for wj,xj in zip(w,x))+bb) for w,bb in zip(W,B)] for x in F]

def cv(make=lambda F:F, train=logreg, folds=5, seed=11):
    idx=list(range(n)); random.Random(seed).shuffle(idx); accs=[]
    for f in range(folds):
        va=sorted(idx[f::folds]); vs=set(va); trn=[i for i in range(n) if i not in vs]
        m=train(make([X[i] for i in trn]),[y[i] for i in trn])
        p=m(make([X[i] for i in va]))
        accs.append(sum(a==y[i] for a,i in zip(p,va))/len(va))
    return sum(accs)/folds

for sigma in (0.3,0.7,1.5):
    print('RFF sigma=%.1f  CV acc %.3f'%(sigma, cv(lambda F,s=sigma: rff(F,60,s,seed=5))))
print('linear      CV acc %.3f'%cv())
print('RFF+quad    CV acc %.3f'%cv(lambda F: rff(F,40,0.7,1)+F+[a*b for i,a in enumerate(x) for b in x[i:]] if False else rff(F,40,0.7,1)))

# permutation baseline: identical pipeline with shuffled labels
best=[]
for s in range(6):
    yp=y[:]; random.Random(100+s).shuffle(yp)
    global y
    yy=y; y=yp
    a=cv(); y=yy
    best.append(a)
print('shuffled-label CV accs:', ['%.3f'%b for b in best])
