import csv, math, random
random.seed(0)

tr=list(csv.DictReader(open('/work/data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in tr]
y=[int(r['label']) for r in tr]
n=len(y)

def cv(make_feat, train_fn, folds=5, seed=1):
    idx=list(range(n)); random.Random(seed).shuffle(idx)
    accs=[]
    for f in range(folds):
        va=set(idx[f::folds])
        trn=[i for i in range(n) if i not in va]
        model=train_fn([make_feat(X[i]) for i in trn],[y[i] for i in trn])
        preds=model([make_feat(X[i]) for i in va])
        accs.append(sum(p==y[i] for p,i in zip(preds,sorted(va)))/len(va))
    return sum(accs)/len(accs)

def make_logreg(predict_fn_feats, l2=1e-2, lr=0.5, epochs=400):
    def train(F, Y):
        d=len(F[0]); w=[0.0]*d; b=0.0
        for ep in range(epochs):
            g=[0.0]*d; gb=0.0
            for x,t in zip(F,Y):
                z=sum(wi*xi for wi,xi in zip(w,x))+b
                p=1/(1+math.exp(-max(-30,min(30,z))))
                e=p-t
                for j in range(d): g[j]+=e*x[j]
                gb+=e
            m=len(F)
            for j in range(d): w[j]-=lr*(g[j]/m+l2*w[j])
            b-=lr*gb/m
        def pred(F2):
            out=[]
            for x in F2:
                z=sum(wi*xi for wi,xi in zip(w,x))+b
                out.append(1 if z>0 else 0)
            return out
        return pred
    return train

ident=lambda x: x
quad=lambda x: x+[a*b for i,a in enumerate(x) for b in x[i:]]
cubic=lambda x: x+[a*b for i,a in enumerate(x) for b in x[i:]]

print('linear  ', cv(ident, make_logreg(0)))
print('quad    ', cv(quad, make_logreg(0)))
