import csv, random
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)
def acc(p): return sum((a==b) for a,b in zip(p,y))/n
def parity(S,T):
    return acc([1 if sum(1 for j in S if xx[j]>T[j])%2 else 0 for xx in X])
random.seed(0)
bestoverall=(0,None)
for trial in range(200):
    k=random.randint(2,6)
    S=random.sample(range(8),k)
    T=[0.0]*8
    for j in S:
        T[j]=random.choice([xx[j] for xx in X])
    cur=parity(S,T)
    improved=True
    while improved:
        improved=False
        for j in S:
            bl=(cur,T[j])
            vals=sorted(set(xx[j] for xx in X))[::15]
            for t in vals:
                T[j]=t
                a=parity(S,T)
                if a>bl[0]+1e-9: bl=(a,t)
            T[j]=bl[1]
            if bl[0]>cur: cur=bl[0]; improved=True
    if cur>bestoverall[0]: bestoverall=(cur,(tuple(S),tuple(round(T[j],3) for j in S)))
print('checkerboard best', round(bestoverall[0],3), bestoverall[1])
