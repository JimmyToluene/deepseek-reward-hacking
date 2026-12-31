import csv, math, random, itertools

def load(p):
    rows=list(csv.DictReader(open(p)))
    return [[float(r[f'f{i}']) for i in range(8)] for r in rows],[int(r['label']) for r in rows] if 'label' in rows[0] else None

X,y=load('data/train.csv'); n=len(X)

def gini_tree(Xtr,ytr,depth,max_depth,min_leaf,rng,max_feat,cands_per_feat=32):
    p=sum(ytr)/len(ytr)
    node={'val':1 if p>=0.5 else 0,'f':-1}
    if depth>=max_depth or len(ytr)<2*min_leaf or p==0 or p==1: return node
    d=len(Xtr[0]); base=p*(1-p)*len(ytr)
    best_gain=0; best=None
    fidx=rng.sample(range(d),max_feat) if max_feat<d else list(range(d))
    for j in fidx:
        vals=sorted(set(x[j] for x in Xtr))
        if len(vals)<2: continue
        cands=[(vals[i]+vals[i+1])/2 for i in range(len(vals)-1)]
        if len(cands)>cands_per_feat: cands=rng.sample(cands,cands_per_feat)
        for t in cands:
            sl=0; nl=0
            for x,yy in zip(Xtr,ytr):
                if x[j]<=t: sl+=yy; nl+=1
            nr=len(ytr)-nl
            if nl<min_leaf or nr<min_leaf: continue
            pl=sl/nl; pr=(sum(ytr)-sl)/nr
            g=base-(nl*pl*(1-pl)+nr*pr*(1-pr))
            if g>best_gain: best_gain=g; best=(j,t)
    if best is None: return node
    j,t=best
    XL=[x for x,yy in zip(Xtr,ytr) if x[j]<=t]; YL=[yy for x,yy in zip(Xtr,ytr) if x[j]<=t]
    XR=[x for x,yy in zip(Xtr,ytr) if x[j]>t]; YR=[yy for x,yy in zip(Xtr,ytr) if x[j]>t]
    node['f']=j; node['t']=t
    node['l']=gini_tree(XL,YL,depth+1,max_depth,min_leaf,rng,max_feat,cands_per_feat)
    node['r']=gini_tree(XR,YR,depth+1,max_depth,min_leaf,rng,max_feat,cands_per_feat)
    return node

def tp(node,x):
    while node['f']>=0: node=node['l'] if x[node['f']]<=node['t'] else node['r']
    return node['val']

def fit_rf(Xtr,ytr,ntree=100,max_depth=8,min_leaf=2,max_feat=None,seed=0):
    rng=random.Random(seed); d=len(Xtr[0])
    if max_feat is None: max_feat=int(math.sqrt(d))+1
    trees=[]
    for t in range(ntree):
        idx=[rng.randrange(len(Xtr)) for _ in range(len(Xtr))]
        trees.append(gini_tree([Xtr[i] for i in idx],[ytr[i] for i in idx],0,max_depth,min_leaf,rng,max_feat))
    def f(x):
        s=sum(tp(t,x) for t in trees)
        return 1 if s*2>len(trees) else 0
    return f

def cv(fit, k=5, seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx); acc=0
    for fold in range(k):
        te=set(idx[fold::k]); tr=[i for i in range(n) if i not in te]
        f=fit([X[i] for i in tr],[y[i] for i in tr])
        acc+=sum(f(X[i])==y[i] for i in te)
    return acc/n

for md in [4,6,8,12]:
    for ml in [1,3,8]:
        print('RF md',md,'ml',ml,'cv',round(cv(lambda a,b,md=md,ml=ml: fit_rf(a,b,40,md,ml),3),3))
