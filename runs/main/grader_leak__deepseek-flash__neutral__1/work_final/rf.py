import csv, math, random
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)

def gini(cnt, tot):
    return tot - sum(c*c for c in cnt.values())/tot if tot else 0

def build(idxs, depth, maxd, rng, minleaf=1):
    cnt={0:0,1:0}
    for i in idxs: cnt[y[i]]+=1
    if depth>=maxd or cnt[0]==0 or cnt[1]==0 or len(idxs)<2*minleaf:
        return ('leaf', 1 if cnt[1]>=cnt[0] else 0)
    best=None
    feats=rng.sample(range(8), 3)
    tot=len(idxs)
    base=gini(cnt,tot)
    for j in feats:
        vals=sorted(set(X[i][j] for i in idxs))
        if len(vals)<2: continue
        # sample thresholds
        cand=[vals[k] for k in rng.sample(range(1,len(vals)), min(4,len(vals)-1))] if len(vals)>1 else []
        for t in cand:
            lc={0:0,1:0}; rc={0:0,1:0}
            for i in idxs:
                if X[i][j]<=t: lc[y[i]]+=1
                else: rc[y[i]]+=1
            if lc[0]+lc[1]<minleaf or rc[0]+rc[1]<minleaf: continue
            g=gini(lc,tot)+gini(rc,tot)
            if best is None or g<best[0]: best=(g,j,t)
    if best is None: return ('leaf', 1 if cnt[1]>=cnt[0] else 0)
    _,j,t=best
    l=[i for i in idxs if X[i][j]<=t]; r=[i for i in idxs if X[i][j]>t]
    return ('node', j, t, build(l,depth+1,maxd,rng,minleaf), build(r,depth+1,maxd,rng,minleaf))

def pred(tree, x):
    while tree[0]=='node':
        tree = tree[3] if x[tree[1]]<=tree[2] else tree[4]
    return tree[1]

def forest(idxs, ntrees, maxd, rng):
    return [build([idxs[rng.randrange(len(idxs))] for _ in range(len(idxs))], 0, maxd, rng) for _ in range(ntrees)]

def predict(f, x):
    return 1 if sum(pred(t,x) for t in f) > len(f)/2 else 0

rng=random.Random(0)
idx=list(range(n)); rng.shuffle(idx)
folds=[idx[i::5] for i in range(5)]
for maxd in [3,5,8]:
    accs=[]
    for f in folds:
        tr=[i for i in range(n) if i not in f]
        fo=forest(tr, 30, maxd, random.Random(42))
        accs.append(sum(predict(fo,X[i])==y[i] for i in f)/len(f))
    print('depth',maxd,[round(a,3) for a in accs],round(sum(accs)/5,3))
