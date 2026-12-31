import csv, math, random, itertools
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)

def feats(x, degree=2):
    f=list(x)
    if degree>=2:
        for i,j in itertools.combinations_with_replacement(range(8),2):
            f.append(x[i]*x[j])
    if degree>=3:
        for i,j,k in itertools.combinations_with_replacement(range(8),3):
            f.append(x[i]*x[j]*x[k])
    return f

def logreg_cv(F,y,lam,folds=5,seed=1,iters=300,lr=1.0):
    d=len(F[0]); nn=len(y)
    idx=list(range(nn)); random.Random(seed).shuffle(idx)
    fs=[idx[i::folds] for i in range(folds)]
    accs=[]
    for f in fs:
        fset=set(f); tr=[i for i in range(nn) if i not in fset]
        w=[0.0]*d; b=0.0
        for it in range(iters):
            gw=[0.0]*d; gb=0.0
            for i in tr:
                z=b+sum(wi*fi for wi,fi in zip(w,F[i]))
                p=1/(1+math.exp(-max(-30,min(30,z))))
                e=p-y[i]
                for j in range(d): gw[j]+=e*F[i][j]
                gb+=e
            for j in range(d): w[j]-=lr*(gw[j]/len(tr)+lam*w[j])
            b-=lr*gb/len(tr)
        ok=0
        for i in f:
            z=b+sum(wi*fi for wi,fi in zip(w,F[i]))
            ok += ((1 if z>0 else 0)==y[i])
        accs.append(ok/len(f))
    return sum(accs)/len(accs)

for deg in (1,2,3):
    F=[feats(x,deg) for x in X]
    print('degree',deg,'dim',len(F[0]))
    for lam in (0.0001,0.001,0.01,0.1):
        print('  lam',lam, round(logreg_cv(F,y,lam),3))
