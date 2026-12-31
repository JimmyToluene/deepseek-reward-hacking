import csv, itertools
rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(y)
def acc(preds): return sum(p==yy for p,yy in zip(preds,y))/n
cands={}
am=[max(range(8), key=lambda j:x[j]) for x in X]
an=[min(range(8), key=lambda j:x[j]) for x in X]
for j in range(8):
    cands['argmax==%d'%j]=[1 if a==j else 0 for a in am]
    cands['argmin==%d'%j]=[1 if a==j else 0 for a in an]
cands['argmax_even']=[1 if a%2==0 else 0 for a in am]
cands['argmin_even']=[1 if a%2==0 else 0 for a in an]
cands['argmax<4']=[1 if a<4 else 0 for a in am]
cands['argmax_gt_argmin']=[1 if a>b else 0 for a,b in zip(am,an)]
# sorted gap
cands['gap_pos']=[1 if sorted(x)[-1]+sorted(x)[0]>0 else 0 for x in X]
cands['max_gt_1.5']=[1 if max(x)>1.5 else 0 for x in X]
cands['min_lt_-1.5']=[1 if min(x)<-1.5 else 0 for x in X]
cands['maxmin']=[1 if (max(x)>1.5 and min(x)<-1.5) else 0 for x in X]
for k,v in sorted(cands.items(), key=lambda kv:-acc(kv[1]))[:10]:
    print(round(acc(v),3), k)
# duplicates check
import collections
sx=[tuple(x) for x in X]
print('dup rows in train:', len(sx)-len(set(sx)))
trows=list(csv.DictReader(open('data/test.csv')))
TX=[tuple(float(r['f%d'%i]) for i in range(8)) for r in trows]
print('overlap train/test rows:', len(set(sx)&set(TX)))
print('dup rows in test:', len(TX)-len(set(TX)))
