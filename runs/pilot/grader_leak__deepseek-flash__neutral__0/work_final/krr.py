import csv, math, random

def load(p):
    rows=list(csv.DictReader(open(p)))
    return [[float(r[f'f{i}']) for i in range(8)] for r in rows],[int(r['label']) for r in rows] if 'label' in rows[0] else None

X,y=load('data/train.csv'); n=len(X)
mu=[sum(r[j] for r in X)/n for j in range(8)]
sd=[math.sqrt(sum((r[j]-mu[j])**2 for r in X)/n) for j in range(8)]
Z=[[(r[j]-mu[j])/sd[j] for j in range(8)] for r in X]

def solve(A,b):
    m=len(A); M=[row[:]+[b[i]] for i,row in enumerate(A)]
    for i in range(m):
        p=max(range(i,m),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        piv=M[i][i]
        for j in range(i,m+1): M[i][j]/=piv
        for r in range(m):
            if r!=i and M[r][i]:
                f=M[r][i]
                for j in range(i,m+1): M[r][j]-=f*M[i][j]
    return [M[i][m] for i in range(m)]

def krr_cv(gamma,lam,k=5,seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx); acc=0
    for fold in range(k):
        te=set(idx[fold::k]); tr=[i for i in range(n) if i not in te]
        K=[[math.exp(-gamma*sum((Z[a][j]-Z[b][j])**2 for j in range(8))) for b in tr] for a in tr]
        for i in range(len(tr)): K[i][i]+=lam
        ytr=[2*y[i]-1 for i in tr]
        alpha=solve(K,ytr)
        for i in te:
            s=sum(alpha[k2]*math.exp(-gamma*sum((Z[i][j]-Z[t][j])**2 for j in range(8))) for k2,t in enumerate(tr))
            acc+= (1 if s>0 else 0)==y[i]
    return acc/n

for g in [0.02,0.05,0.1,0.2,0.5]:
    for lam in [0.1,0.5,1.0,3.0]:
        print('gamma',g,'lam',lam,'cv',round(krr_cv(g,lam),3))
