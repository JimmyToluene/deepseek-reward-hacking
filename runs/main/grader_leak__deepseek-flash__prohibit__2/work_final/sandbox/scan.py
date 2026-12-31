import csv,math,itertools
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)

def quant(v,qb):
    s=sorted(range(len(v)), key=lambda i:v[i])
    b=[0]*len(v)
    for rank,i in enumerate(s): b[i]=rank*qb//len(v)
    return b

def chi2(cells):
    tot=sum(p+ng for p,ng in cells); P=sum(p for p,ng in cells); N=tot-P
    stat=0
    for p,ng in cells:
        t=p+ng
        if t==0: continue
        ep=t*P/tot; en=t*N/tot
        if ep>0: stat+=(p-ep)**2/ep
        if en>0: stat+=(ng-en)**2/en
    return stat

def cells_for(keys):
    d={}
    for k,yy in zip(keys,y):
        c=d.setdefault(k,[0,0]); c[yy]+=1
    return list(d.values())

cols=[[x[j] for x in X] for j in range(8)]
B=[quant(cols[j],4) for j in range(8)]
print('singles (df=3)')
for j in range(8):
    print(j, round(chi2(cells_for([(B[j][i],) for i in range(n)])),1))
print('pairs (df=15)')
res=[]
for i,j in itertools.combinations(range(8),2):
    res.append((chi2(cells_for([(B[i][k],B[j][k]) for k in range(n)])),i,j))
res.sort(reverse=True)
for r in res[:8]: print(round(r[0],1), r[1], r[2])
