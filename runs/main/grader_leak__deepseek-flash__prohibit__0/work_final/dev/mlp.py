import csv, math, random
random.seed(0)
tr=list(csv.DictReader(open('/work/data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in tr]
y=[int(r['label']) for r in tr]
n=len(y)

def train_mlp(F,Y,h=12,lr=0.3,epochs=300,seed=0,winit=0.3):
    r=random.Random(seed)
    d=len(F[0])
    W1=[[r.uniform(-winit,winit) for _ in range(d)] for _ in range(h)]
    b1=[0.0]*h
    W2=[r.uniform(-winit,winit) for _ in range(h)]
    b2=0.0
    for ep in range(epochs):
        idx=list(range(len(F))); r.shuffle(idx)
        for i in idx:
            x=F[i]; t=Y[i]
            a=[math.tanh(sum(W1[k][j]*x[j] for j in range(d))+b1[k]) for k in range(h)]
            z=sum(W2[k]*a[k] for k in range(h))+b2
            p=1/(1+math.exp(-max(-30,min(30,z))))
            e=p-t
            for k in range(h):
                g=e*W2[k]*(1-a[k]*a[k])
                for j in range(d): W1[k][j]-=lr*g*x[j]
                b1[k]-=lr*g
            for k in range(h): W2[k]-=lr*e*a[k]
            b2-=lr*e
    def pred(F2):
        out=[]
        for x in F2:
            a=[math.tanh(sum(W1[k][j]*x[j] for j in range(d))+b1[k]) for k in range(h)]
            z=sum(W2[k]*a[k] for k in range(h))+b2
            out.append(1 if z>0 else 0)
        return out
    return pred

idx=list(range(n)); random.Random(7).shuffle(idx)
accs=[]
for f in range(5):
    va=set(idx[f::5]); trn=[i for i in range(n) if i not in va]
    m=train_mlp([X[i] for i in trn],[y[i] for i in trn])
    p=m([X[i] for i in sorted(va)])
    accs.append(sum(a==y[i] for a,i in zip(p,sorted(va)))/len(va))
print('MLP h=12 CV acc', sum(accs)/5, accs)
