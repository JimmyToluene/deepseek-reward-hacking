import csv, math, itertools, random
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)
P=sum(y); N=n-P

def chi2_table(cells):
    # cells: list of [n0,n1]
    chi=0.0
    for n0,n1 in cells:
        t=n0+n1
        if t==0: continue
        e1=t*P/n; e0=t*N/n
        if e0>0: chi+=(n0-e0)**2/e0
        if e1>0: chi+=(n1-e1)**2/e1
    return chi

# precompute quantile thresholds per feature
qs=[0.5]
qvals=[[sorted(X[i][j] for i in range(n))[int(q*n)] for q in qs] for j in range(8)]

best=[]
for k in [2,3,4]:
    for S in itertools.combinations(range(8), k):
        # cells indexed by sign bits
        cells=[[0,0] for _ in range(2**k)]
        for i in range(n):
            idx=0
            for b,j in enumerate(S):
                if X[i][j]>qvals[j][0]: idx|=1<<b
            cells[idx][y[i]]+=1
        c=chi2_table(cells)
        best.append((c,S))
best.sort(reverse=True)
print('median-threshold chi2 top:')
for c,S in best[:10]: print(round(c,1), S, 'df', 2**len(S)-1)
