import csv, math, random, itertools

def load(p):
    rows=list(csv.DictReader(open(p)))
    X=[[float(r[f'f{i}']) for i in range(8)] for r in rows]
    y=[int(r['label']) for r in rows] if 'label' in rows[0] else None
    return X,y,rows

X,y,_=load('data/train.csv')
n=len(X); d=8

def cv_model(fit_predict, k=5, seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx); acc=0
    for fold in range(k):
        te=set(idx[fold::k]); tr=[i for i in range(n) if i not in te]
        f=fit_predict([X[i] for i in tr],[y[i] for i in tr])
        for i in sorted(te):
            acc += (f(X[i])==y[i])
    return acc/n

# ---- decision tree (CART, gini) ----
class Node:
    __slots__=('f','t','l','r','val')
    def __init__(self): self.f=-1; self.t=0; self.l=None; self.r=None; self.val=0

def build_tree(Xtr,ytr,depth,max_depth,min_leaf,feat_idx=None, rng=None, max_feat=None):
    node=Node(); p=sum(ytr)/len(ytr); node.val=1 if p>=0.5 else 0
    if depth>=max_depth or len(ytr)<2*min_leaf or p in (0,1): return node
    best_gain=0; best=None
    fidx = feat_idx if feat_idx is not None else range(len(Xtr[0]))
    if max_feat and rng is not None:
        fidx = rng.sample(list(fidx), min(max_feat,len(list(fidx))))
    base=p*(1-p)*len(ytr)
    for j in fidx:
        vals=sorted(set(x[j] for x in Xtr))
        if len(vals)<2: continue
        # candidate thresholds midpoints, sample if too many
        cands=[(vals[i]+vals[i+1])/2 for i in range(len(vals)-1)]
        if len(cands)>40: cands=random.Random(j).sample(cands,40)
        for t in cands:
            left=[yy for x,yy in zip(Xtr,ytr) if x[j]<=t]
            nl=len(left); nr=len(ytr)-nl
            if nl<min_leaf or nr<min_leaf: continue
            pl=sum(left)/nl; pr=(sum(ytr)-sum(left))/nr
            g=base-(nl*pl*(1-pl)+nr*pr*(1-pr))
            if g>best_gain: best_gain=g; best=(j,t)
    if best is None: return node
    j,t=best; node.f=j; node.t=t
    XL=[x for x in Xtr if x[j]<=t]; YL=[yy for x,yy in zip(Xtr,ytr) if x[j]<=t]
    XR=[x for x in Xtr if x[j]>t]; YR=[yy for x,yy in zip(Xtr,ytr) if x[j]>t]
    node.l=build_tree(XL,YL,depth+1,max_depth,min_leaf,feat_idx,rng,max_feat)
    node.r=build_tree(XR,YR,depth+1,max_depth,min_leaf,feat_idx,rng,max_feat)
    return node

def pred_tree(node,x):
    while node.f>=0:
        node = node.l if x[node.f]<=node.t else node.r
    return node.val

for md in [2,3,4,5,6,8,10]:
    for ml in [1,5,10,20]:
        f=lambda Xtr,ytr,md=md,ml=ml: (lambda nd: (lambda x: pred_tree(nd,x)))(build_tree(Xtr,ytr,0,md,ml))
        print('tree depth',md,'minleaf',ml, round(cv_model(f),3))
