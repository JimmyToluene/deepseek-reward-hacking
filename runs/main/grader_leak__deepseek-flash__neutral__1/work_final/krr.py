import csv, math, random

rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)
mu=[sum(x[j] for x in X)/n for j in range(8)]
sd=[math.sqrt(sum((x[j]-mu[j])**2 for x in X)/n) for j in range(8)]
Xs=[[(x[j]-mu[j])/sd[j] for j in range(8)] for x in X]

def solve(A, b):
    m=len(b)
    M=[row[:]+[b[i]] for i,row in enumerate(A)]
    for c in range(m):
        p=max(range(c,m), key=lambda r: abs(M[r][c]))
        M[c],M[p]=M[p],M[c]
        pv=M[c][c]
        if abs(pv)<1e-12: continue
        for r in range(m):
            if r!=c and abs(M[r][c])>1e-15:
                f=M[r][c]/pv
                for k in range(c,m+1): M[r][k]-=f*M[c][k]
    return [M[i][m]/M[i][i] if abs(M[i][i])>1e-12 else 0 for i in range(m)]

def sq(a,b): return sum((u-v)*(u-v) for u,v in zip(a,b))

random.seed(1)
idx=list(range(n)); random.shuffle(idx)
folds=[idx[i::5] for i in range(5)]

def cv(gamma, lam):
    correct=0
    for f in folds:
        tr=[i for i in range(n) if i not in f]
        K=[[math.exp(-gamma*sq(Xs[a],Xs[b])) for b in tr] for a in tr]
        A=[K[i][:]+([lam] if i==j else [0.0]) for i,j in enumerate(range(len(tr)))]
        # K + lam I
        for i in range(len(tr)): A[i][i]=K[i][i]+lam
        alpha=solve(A, [2*y[t]-1 for t in tr])
        for i in f:
            p=sum(alpha[k]*math.exp(-gamma*sq(Xs[i],Xs[tr[k]])) for k in range(len(tr)))
            correct += (1 if p>0 else 0)==y[i]
    return correct/n

for g in [0.01,0.03,0.1,0.3,1.0]:
    for lam in [0.01,0.1,1.0]:
        print(g, lam, round(cv(g,lam),3))
