import csv, math, random

def load(p):
    rows=list(csv.DictReader(open(p)))
    return [[float(r[f'f{i}']) for i in range(8)] for r in rows],[int(r['label']) for r in rows] if 'label' in rows[0] else None,rows

X,y,_=load('data/train.csv'); n=len(X); d=8
mu=[sum(r[j] for r in X)/n for j in range(d)]
sd=[math.sqrt(sum((r[j]-mu[j])**2 for r in X)/n) for j in range(d)]
Z=[[(r[j]-mu[j])/sd[j] for j in range(d)] for r in X]

def train_nn(Xtr,ytr,H=16,epochs=300,lr=0.3,seed=0,l2=1e-3):
    rng=random.Random(seed); din=len(Xtr[0])
    W1=[[rng.gauss(0,1/math.sqrt(din)) for _ in range(din)] for _ in range(H)]
    b1=[0.0]*H
    W2=[rng.gauss(0,1/math.sqrt(H)) for _ in range(H)]
    b2=0.0
    m=len(Xtr)
    for ep in range(epochs):
        gW1=[[0.0]*din for _ in range(H)]; gb1=[0.0]*H; gW2=[0.0]*H; gb2=0.0
        for xi,yi in zip(Xtr,ytr):
            h=[math.tanh(sum(W1[k][j]*xi[j] for j in range(din))+b1[k]) for k in range(H)]
            z=sum(W2[k]*h[k] for k in range(H))+b2
            z=max(-30,min(30,z)); p=1/(1+math.exp(-z)); e=p-yi
            gb2+=e
            for k in range(H):
                gW2[k]+=e*h[k]
                dh=e*W2[k]*(1-h[k]*h[k])
                gb1[k]+=dh
                for j in range(din): gW1[k][j]+=dh*xi[j]
        b2-=lr*gb2/m
        for k in range(H):
            W2[k]-=lr*(gW2[k]/m+l2*W2[k]); b1[k]-=lr*gb1[k]/m
            for j in range(din): W1[k][j]-=lr*(gW1[k][j]/m+l2*W1[k][j])
    def f(x):
        h=[math.tanh(sum(W1[k][j]*x[j] for j in range(din))+b1[k]) for k in range(H)]
        return 1 if sum(W2[k]*h[k] for k in range(H))+b2>0 else 0
    return f

def cv(H,epochs,lr,seed=0,k=5):
    idx=list(range(n)); random.Random(1).shuffle(idx); acc=0
    for fold in range(k):
        te=set(idx[fold::k]); tr=[i for i in range(n) if i not in te]
        f=train_nn([Z[i] for i in tr],[y[i] for i in tr],H,epochs,lr,seed)
        acc+=sum(f(Z[i])==y[i] for i in te)
    return acc/n

for H in [4,8,16,32]:
    for lr in [0.1,0.3]:
        print('H',H,'lr',lr,'cv',round(cv(H,200,lr),3))
# train accuracy
f=train_nn(Z,y,H=32,epochs=500,lr=0.3)
print('train acc', sum(f(z)==yy for z,yy in zip(Z,y))/n)
