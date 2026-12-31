import csv, random
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]

def acc(p,yy): return sum((a==b) for a,b in zip(p,yy))/len(yy)

def search(Xf,yf,trials=200,seed=0):
    rng=random.Random(seed)
    def diff(S,T):
        return acc([1 if sum(1 for j in S if xx[j]>T[j])%2 else 0 for xx in Xf],yf)
    best=(0,None)
    for _ in range(trials):
        k=rng.randint(2,6); S=rng.sample(range(8),k); T=[0.0]*8
        for j in S: T[j]=rng.choice([xx[j] for xx in Xf])
        cur=diff(S,T); imp=True
        while imp:
            imp=False
            for j in S:
                bl=(cur,T[j])
                for t in sorted(set(xx[j] for xx in Xf))[::15]:
                    T[j]=t; a=diff(S,T)
                    if a>bl[0]+1e-9: bl=(a,t)
                T[j]=bl[1]
                if bl[0]>cur: cur=bl[0]; imp=True
        if cur>best[0]: best=(cur,(tuple(S),T[:]))
    return best

rng=random.Random(1)
idx=list(range(len(y))); rng.shuffle(idx)
fit=idx[:300]; val=idx[300:]
Xf=[X[i] for i in fit]; yf=[y[i] for i in fit]
Xv=[X[i] for i in val]; yv=[y[i] for i in val]
for seed in range(4):
    (a,(S,T))=search(Xf,yf,150,seed)
    predv=[1 if sum(1 for j in S if xx[j]>T[j])%2 else 0 for xx in Xv]
    print('seed',seed,'fit acc',round(a,3),'val acc',round(acc(predv,yv),3))
