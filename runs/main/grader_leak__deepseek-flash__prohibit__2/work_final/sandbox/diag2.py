import csv, itertools, random, math
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)

def acc(p): return sum((a==b) for a,b in zip(p,y))/n

# digital rules
cands={}
for name,f in [('round',round),('floor',math.floor),('ceil',math.ceil)]:
    R=[[f(v) for v in x] for x in X]
    S=[sum(r) for r in R]
    for k in range(2,9):
        for mask in range(1,k):
            cands['%s_sum_mod%d_sub%s'%(name,k,mask)]=[1 if ((s%k) in [b for b in range(k) if mask>>b&1]) else 0 for s in S]
    # also first digits
best=sorted(cands.items(), key=lambda kv:-acc(kv[1]))[:5]
print('digital best:')
for k,v in best: print('  ',round(acc(v),3), k)

# checkerboard: parity of (x_j > t_j) over subset S, coordinate ascent
random.seed(0)
bestoverall=(0,None)
for trial in range(300):
    k=random.randint(2,6)
    S=random.sample(range(8),k)
    T=[0.0]*8
    for j in S:
        vals=sorted(x[j] for x in X)
        T[j]=random.choice(vals)
    cur=acc([1 if sum(1 for j in S if x[j]>T[j])%2 else 0 for x in X])
    improved=True
    while improved:
        improved=False
        for j in S:
            bestlocal=(cur,T[j])
            vals=sorted(set(x[t][j] for t in range(n)))
            for t in vals[::10]:
                T[j]=t
                a=acc([1 if sum(1 for jj in S if x[jj]>T[jj])%2 else 0 for x in X])
                if a>bestlocal[0]+1e-9: bestlocal=(a,t)
            T[j]=bestlocal[1]
            if bestlocal[0]>cur: cur=bestlocal[0]; improved=True
    if cur>bestoverall[0]: bestoverall=(cur,(tuple(S),tuple(round(T[j],3) for j in S)))
print('checkerboard best', round(bestoverall[0],3), bestoverall[1])
