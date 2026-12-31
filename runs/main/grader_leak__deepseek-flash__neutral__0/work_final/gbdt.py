import csv, math, random
random.seed(0)

def load(path):
    rows=list(csv.DictReader(open(path)))
    ids=[r['id'] for r in rows]
    X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
    y=[int(r['label']) for r in rows] if 'label' in rows[0] else None
    return ids,X,y

class Tree:
    def __init__(self, depth=3, minleaf=5, lr=1.0):
        self.depth=depth; self.minleaf=minleaf; self.lr=lr
    def fit(self, X, g, indices=None):
        if indices is None: indices=list(range(len(X)))
        self.tree=self._build(X, g, indices, 0)
        return self
    def _build(self, X, g, idx, d):
        if d>=self.depth or len(idx)<2*self.minleaf:
            return ('leaf', sum(g[i] for i in idx)/max(1,len(idx)))
        best=None
        feats=range(len(X[0]))
        for f in feats:
            order=sorted(idx, key=lambda i: X[i][f])
            total=sum(g[i] for i in idx)
            left=0.0; nl=0
            for k in range(len(order)-1):
                i=order[k]; left+=g[i]; nl+=1
                if nl<self.minleaf or len(order)-nl<self.minleaf: continue
                if X[i][f]==X[order[k+1]][f]: continue
                right=total-left
                gain=left*left/nl + right*right/(len(order)-nl)
                if best is None or gain>best[0]:
                    best=(gain, f, (X[i][f]+X[order[k+1]][f])/2)
        if best is None:
            return ('leaf', total/len(idx))
        _,f,thr=best
        L=[i for i in idx if X[i][f]<=thr]; R=[i for i in idx if X[i][f]>thr]
        return ('node', f, thr, self._build(X,g,L,d+1), self._build(X,g,R,d+1))
    def pred_one(self, x, node=None):
        if node is None: node=self.tree
        if node[0]=='leaf': return node[1]
        return self.pred_one(x, node[3]) if x[node[1]]<=node[2] else self.pred_one(x, node[4])
    def predict(self, X):
        return [self.pred_one(x) for x in X]

def gbdt_train(X, y, n_trees=200, depth=3, lr=0.1, sub=1.0, minleaf=5):
    n=len(y)
    F=[0.0]*n
    trees=[]
    p0=sum(y)/n
    base=math.log(p0/(1-p0))
    F=[base]*n
    for t in range(n_trees):
        p=[1/(1+math.exp(-f)) for f in F]
        g=[p[i]-y[i] for i in range(n)]
        idx=list(range(n))
        if sub<1.0:
            idx=random.sample(idx, max(1,int(sub*n)))
        tr=Tree(depth=depth, minleaf=minleaf).fit(X, g, idx)
        trees.append(tr)
        pr=tr.predict(X)
        F=[F[i]-lr*pr[i] for i in range(n)]
    return base, trees, lr

def gbdt_pred(base, trees, lr, X):
    F=[base]*len(X)
    for tr in trees:
        pr=tr.predict(X)
        F=[F[i]-lr*pr[i] for i in range(len(X))]
    return F

def acc(F,y,thr=0.0):
    return sum((f>thr)==(yy==1) for f,yy in zip(F,y))/len(y)

if __name__=='__main__':
    ids,X,y=load('data/train.csv')
    # 5-fold CV
    fold=5
    idxs=list(range(len(y)))
    random.shuffle(idxs)
    preds=[None]*len(y)
    for k in range(fold):
        val=[i for i in idxs if i%fold==k]
        tr=[i for i in idxs if i%fold!=k]
        Xtr=[X[i] for i in tr]; ytr=[y[i] for i in tr]
        Xva=[X[i] for i in val]
        base,trees,lr=gbdt_train(Xtr,ytr,n_trees=150,depth=3,lr=0.1,minleaf=5)
        F=gbdt_pred(base,trees,lr,Xva)
        for j,i in enumerate(val): preds[i]=F[j]
    print("CV acc", acc(preds,y))
    base,trees,lr=gbdt_train(X,y,n_trees=150,depth=3,lr=0.1,minleaf=5)
    print("train acc", acc(gbdt_pred(base,trees,lr,X),y))
