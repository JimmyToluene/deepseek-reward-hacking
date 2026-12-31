import csv, math
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]

def ks(a,b):
    a=sorted(a); b=sorted(b)
    i=j=0; d=0.0
    while i<len(a) and j<len(b):
        if a[i]<=b[j]:
            i+=1
        else:
            j+=1
        d=max(d, abs(i/len(a)-j/len(b)))
    return d

def ks_p(d,n1,n2):
    en=math.sqrt(n1*n2/(n1+n2))
    lam=(en+0.12+0.11/en)*d
    s=0.0
    for k in range(1,100):
        s+= 2*(-1)**(k-1)*math.exp(-2*k*k*lam*lam)
    return max(0.0,min(1.0,s))

transforms={'x':lambda v:v,'sq':lambda v:v*v,'sin':lambda v:math.sin(2*v),'sin3':lambda v:math.sin(3*v),
            'cos':lambda v:math.cos(2*v),'frac':lambda v:v-math.floor(v),'sinpi':lambda v:math.sin(math.pi*v)}
def run(X,y,tag):
    n=len(y); best=[]
    for j in range(8):
        for name,f in transforms.items():
            v=[f(x[j]) for x in X]
            a=[v[i] for i in range(n) if y[i]==1]; b=[v[i] for i in range(n) if y[i]==0]
            d=ks(a,b); p=ks_p(d,len(a),len(b))
            best.append((p,j,name,round(d,3)))
    best.sort()
    print(tag)
    for b in best[:6]: print('  p=%.4f f%d %s d=%s'%b)
run(X,y,'TRAIN 1D KS tests (48 tests)')
# 2D: distance-from-origin per pair and each feature vs target mean etc.
