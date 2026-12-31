import csv, itertools, sys
sys.path.insert(0,'sandbox')
from cart import build, pred
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)

def knn_loo(feats, k=5):
    Xs=[[x[j] for j in feats] for x in X]
    ok=0
    for i in range(n):
        d=sorted((sum((Xs[i][t]-Xs[j][t])**2 for t in range(len(feats))),j) for j in range(n) if j!=i)[:k]
        s=sum(y[j] for _,j in d)
        ok += ((1 if 2*s>k else 0)==y[i])
    return ok/n

res=[]
for pair in itertools.combinations(range(8),2):
    for k in (1,5):
        res.append((knn_loo(pair,k), pair, 'knn%d'%k))
res.sort(reverse=True)
for r in res[:12]: print(round(r[0],3), r[1], r[2])
print('--- trees on pairs, depth 3/4/5')
res=[]
for pair in itertools.combinations(range(8),2):
    Xs=[[x[j] for j in pair] for x in X]
    for md in (3,5):
        ok=0
        for i in range(n):
            Xt=[Xs[k] for k in range(n) if k!=i]; yt=[y[k] for k in range(n) if k!=i]
            t=build(Xt,yt,0,md)
            ok+= pred(t,Xs[i])==y[i]
        res.append((ok/n, pair, md))
res.sort(reverse=True)
for r in res[:12]: print(round(r[0],3), r[1], r[2])
