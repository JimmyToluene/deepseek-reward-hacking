import csv, math, random

rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)
random.seed(0)
idx=list(range(n)); random.shuffle(idx)
folds=[idx[i::5] for i in range(5)]

def knn_cv(k):
    correct=0
    for f in folds:
        tr=[i for i in range(n) if i not in f]
        for i in f:
            d=sorted((sum((X[i][j]-X[t][j])**2 for j in range(8)), y[t]) for t in tr)[:k]
            correct += (1 if sum(v for _,v in d) > k/2 else 0) == y[i]
    return correct/n

for k in [1,3,5,7,15]:
    print('knn',k,round(knn_cv(k),3))
