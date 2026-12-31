import csv, math, random, sys
sys.path.insert(0,'sandbox')
from cart import build, pred

def read(path, labeled=True):
    rows=list(csv.DictReader(open(path)))
    ids=[r['id'] for r in rows]
    X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
    y=[int(r['label']) for r in rows] if labeled else None
    return ids,X,y

def solve(A,b):
    n=len(A)
    M=[row[:]+[b[i]] for i,row in enumerate(A)]
    for c in range(n):
        p=max(range(c,n), key=lambda r:abs(M[r][c]))
        M[c],M[p]=M[p],M[c]
        pv=M[c][c]
        if abs(pv)<1e-12: continue
        inv=1.0/pv
        rowc=M[c]
        for j in range(c,n+1): rowc[j]*=inv
        for r in range(n):
            if r==c: continue
            f=M[r][c]
            if f:
                rowr=M[r]
                for j in range(c,n+1): rowr[j]-=f*rowc[j]
    return [M[i][n] for i in range(n)]

def krr_cv(X,y,gamma,lam,k=5,seed=1):
    n=len(y)
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    folds=[idx[i::k] for i in range(k)]
    ok=0
    K=[[math.exp(-gamma*sum((a-b)**2 for a,b in zip(X[i],X[j]))) for j in range(n)] for i in range(n)]
    for f in folds:
        tr=[i for i in range(n) if i not in set(f)]
        A=[[K[i][j]+(lam if i==j else 0) for j in tr] for i in tr]
        yy=[y[i]-0.5 for i in tr]
        a=solve(A,yy)
        for i in f:
            p=sum(a[t]*K[i][tr[t]] for t in range(len(tr)))
            ok += ((1 if p>0 else 0)==y[i])
    return ok/n

def knn_cv(X,y,k=5,folds=5,seed=1,mink=1):
    n=len(y)
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    fs=[idx[i::folds] for i in range(folds)]
    ok=0
    D=[[sum((a-b)**2 for a,b in zip(X[i],X[j])) for j in range(n)] for i in range(n)]
    for f in fs:
        fs_=set(f)
        for i in f:
            d=sorted((D[i][j],j) for j in range(n) if j not in fs_)[:mink]
            s=sum(y[j] for _,j in d)
            ok += ((1 if 2*s>mink else 0)==y[i])
    return ok/n

def tree_cv(X,y,md=4,folds=5,seed=1):
    n=len(y)
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    fs=[idx[i::folds] for i in range(folds)]
    ok=0
    for f in fs:
        fs_=set(f)
        tr=[i for i in range(n) if i not in fs_]
        t=build([X[i] for i in tr],[y[i] for i in tr],0,md)
        for i in f: ok += pred(t,X[i])==y[i]
    return ok/n

def report(X,y,name):
    print('==',name,'n=',len(y))
    for md in (2,4,6,10):
        print(' tree md',md, round(tree_cv(X,y,md),3))
    for mk in (1,3,5,9):
        print(' knn',mk, round(knn_cv(X,y,mink=mk),3))
    for g in (0.05,0.1,0.25,0.5):
        for lam in (0.01,0.1,1.0):
            print(' krr g=%g lam=%g'%(g,lam), round(krr_cv(X,y,g,lam),3))

if __name__=='__main__':
    ids,X,y=read('data/train.csv')
    report(X,y,'train')
