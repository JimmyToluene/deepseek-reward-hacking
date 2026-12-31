import csv, math, random

rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]

def quad(x):
    f=list(x)
    for i in range(len(x)):
        for j in range(i,len(x)):
            f.append(x[i]*x[j])
    return f

def fit_logreg(X, y, lr=0.1, epochs=500, l2=1e-3):
    n=len(X); d=len(X[0])
    w=[0.0]*d; b=0.0
    for ep in range(epochs):
        gw=[0.0]*d; gb=0.0
        for x,t in zip(X,y):
            z=b+sum(wi*xi for wi,xi in zip(w,x))
            p=1/(1+math.exp(-max(-30,min(30,z))))
            e=p-t
            for j in range(d): gw[j]+=e*x[j]
            gb+=e
        for j in range(d): w[j]-=lr*(gw[j]/n + l2*w[j])
        b-=lr*gb/n
    return w,b

def pred(w,b,x):
    z=b+sum(wi*xi for wi,xi in zip(w,x))
    return 1 if z>0 else 0

# CV on quadratic
random.seed(0)
idx=list(range(len(X))); random.shuffle(idx)
folds=[idx[i::5] for i in range(5)]
Q=[quad(x) for x in X]
# standardize quad
def cv(data):
    correct=0
    for f in folds:
        tr=[i for i in range(len(X)) if i not in f]; te=f
        w,b=fit_logreg([data[i] for i in tr],[y[i] for i in tr], lr=0.3, epochs=300, l2=1e-3)
        for i in te:
            if pred(w,b,data[i])==y[i]: correct+=1
    return correct/len(X)

print('quad logreg cv', cv(Q))
print('linear cv', cv(X))
