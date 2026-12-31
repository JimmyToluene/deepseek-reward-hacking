import csv, math, random
exec(open('rf.py').read().split('for md in')[0])

def cv_score(yv,ntree=30,md=6,ml=3,seed=0):
    idx=list(range(n)); random.Random(seed).shuffle(idx); acc=0
    for fold in range(5):
        te=set(idx[fold::5]); tr=[i for i in range(n) if i not in te]
        f=fit_rf([X[i] for i in tr],[yv[i] for i in tr],ntree,md,ml,seed=fold)
        acc+=sum(f(X[i])==yv[i] for i in te)
    return acc/n
real=cv_score(y)
print('real',round(real,3))
null=[]
for s in range(20):
    rng=random.Random(100+s); yp=y[:]; rng.shuffle(yp)
    null.append(round(cv_score(yp),3))
print('null max',max(null),'mean',round(sum(null)/len(null),3))
print(null)
