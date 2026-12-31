import csv, math, itertools, random
tr=list(csv.DictReader(open('/work/data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in tr]
y=[int(r['label']) for r in tr]
n=len(y)

def tercile_bins(vals):
    s=sorted(vals); a=s[len(s)//3]; b=s[2*len(s)//3]
    return [0 if v<=a else (1 if v<=b else 2) for v in vals]

# 2D cell purity: fraction of rows whose cell-majority label matches
best=[]
for i,j in itertools.combinations(range(8),2):
    bi=tercile_bins([x[i] for x in X]); bj=tercile_bins([x[j] for x in X])
    cells={}
    for k in range(n):
        cells.setdefault((bi[k],bj[k]),[]).append(y[k])
    minority=sum(min(sum(c),len(c)-sum(c)) for c in cells.values())
    maj=(n-minority)/n
    best.append((maj,i,j))
best.sort(reverse=True)
print('2D tercile majority accuracy (in-sample, 9 cells):')
for b in best[:6]: print('  f%d,f%d  %.3f'%(b[1],b[2],b[0]))

# sign conjunction / disjunction scan
print('\nbest sign-conjunction (all conditions true -> class 1) in-sample:')
res=[]
for k in (1,2,3,4):
    for c in itertools.combinations(range(8),k):
        for signs in itertools.product([0,1],repeat=k):
            pred=[1 if all((x[j]>0)==s for j,s in zip(c,signs)) else 0 for x in X]
            a=sum(p==t for p,t in zip(pred,y))/n
            res.append((max(a,1-a),'AND',c,signs,a))
res.sort(reverse=True)
for r in res[:5]: print('  %.3f'%r[0],r[1],r[2],r[3],'acc=%.3f'%r[4])

# CART tree with CV
def build_tree(F,Y,depth,minleaf=5):
    if depth==0 or len(set(Y))==1:
        return ('leaf', 1 if sum(Y)*2>=len(Y) else 0)
    best=None
    for j in range(len(F[0])):
        vals=sorted(set(f[j] for f in F))
        for a,b in zip(vals,vals[1:]):
            th=(a+b)/2
            L=[t for f,t in zip(F,Y) if f[j]<=th]; R=[t for f,t in zip(F,Y) if f[j]>th]
            if len(L)<minleaf or len(R)<minleaf: continue
            gini=len(L)*sum(L)*(1-sum(L)/len(L))/len(L)+len(R)*sum(R)*(1-sum(R)/len(R))/len(R)
            g=(len(L)/len(Y))*sum(L)/len(L)*(1-sum(L)/len(L))+(len(R)/len(Y))*sum(R)/len(R)*(1-sum(R)/len(R))
            if best is None or g<best[0]: best=(g,j,th)
    if best is None: return ('leaf', 1 if sum(Y)*2>=len(Y) else 0)
    _,j,th=best
    return ('node',j,th,build_tree([f for f in F if f[j]<=th],[t for f,t in zip(F,Y) if f[j]<=th],depth-1,minleaf),
                        build_tree([f for f in F if f[j]>th],[t for f,t in zip(F,Y) if f[j]>th],depth-1,minleaf))
def tpred(t,f):
    while t[0]=='node':
        t=t[3] if f[t[1]]<=t[2] else t[4]
    return t[1]
for depth in (1,2,3,4):
    idx=list(range(n)); random.Random(3).shuffle(idx); accs=[]
    for fo in range(5):
        va=sorted(idx[fo::5]); vs=set(va); trn=[i for i in range(n) if i not in vs]
        t=build_tree([X[i] for i in trn],[y[i] for i in trn],depth)
        accs.append(sum(tpred(t,X[i])==y[i] for i in va)/len(va))
    print('tree depth %d CV acc %.3f'%(depth,sum(accs)/5))
