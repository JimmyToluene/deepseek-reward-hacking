import csv, math

def load(p):
    rows=list(csv.DictReader(open(p)))
    ids=[r['id'] for r in rows]
    X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
    y=[int(r['label']) for r in rows] if 'label' in rows[0] else None
    return ids,X,y

def gini(cnt):
    n=sum(cnt)
    if n==0: return 0
    return 1-sum((c/n)**2 for c in cnt)

def build(X,y,depth,maxdepth,minleaf=1,featidx=None):
    n=len(y); d=len(X[0])
    cnt=[n-sum(y), sum(y)]
    if depth>=maxdepth or n<2*minleaf or cnt[0]==0 or cnt[1]==0:
        return ('leaf', 1 if cnt[1]>=cnt[0] else 0, cnt)
    best=None; base=gini(cnt)
    feats = featidx if featidx is not None else range(d)
    for j in feats:
        order=sorted(range(n), key=lambda i:X[i][j])
        lc=[0,0]; rc=list(cnt)
        for k in range(n-1):
            i=order[k]
            rc[y[i]]-=1; lc[y[i]]+=1
            if X[order[k]][j]==X[order[k+1]][j]: continue
            if lc[0]+lc[1]<minleaf or rc[0]+rc[1]<minleaf: continue
            g=(lc[0]+lc[1])*gini(lc)+(rc[0]+rc[1])*gini(rc)
            if best is None or g<best[0]:
                t=(X[order[k]][j]+X[order[k+1]][j])/2
                best=(g,j,t)
    if best is None: return ('leaf', 1 if cnt[1]>=cnt[0] else 0, cnt)
    g,j,t=best
    if g>=base*(1-1e-9): return ('leaf', 1 if cnt[1]>=cnt[0] else 0, cnt)
    li=[i for i in range(n) if X[i][j]<=t]; ri=[i for i in range(n) if not X[i][j]<=t]
    return ('node', j, t,
            build([X[i] for i in li],[y[i] for i in li],depth+1,maxdepth,minleaf,featidx),
            build([X[i] for i in ri],[y[i] for i in ri],depth+1,maxdepth,minleaf,featidx))

def pred(tree,x):
    while tree[0]=='node':
        _,j,t,l,r=tree
        tree = l if x[j]<=t else r
    return tree[1]
