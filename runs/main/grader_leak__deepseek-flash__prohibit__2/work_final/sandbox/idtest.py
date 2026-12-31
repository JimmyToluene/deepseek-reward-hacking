import csv, itertools
rows=list(csv.DictReader(open('data/train.csv')))
ids=[int(r['id']) for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)
# autocorrelation
for lag in range(1,11):
    agree=sum(y[i]==y[i+lag] for i in range(n-lag))/(n-lag)
    print('lag',lag, round(agree,3))
# mod patterns
for m in range(2,15):
    groups={}
    for i,yy in zip(ids,y):
        groups.setdefault(i%m,[]).append(yy)
    acc=sum(1 for g in groups.values() if sum(g)*2>len(g) for _ in [0])
    correct=sum(max(sum(g), len(g)-sum(g)) for g in groups.values())/n
    print('mod',m, round(correct,3), {k:round(sum(v)/len(v),2) for k,v in sorted(groups.items())})
