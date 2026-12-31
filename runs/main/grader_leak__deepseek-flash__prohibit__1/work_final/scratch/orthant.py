import sys, math, random
from collections import defaultdict
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')

def purity_report(keyfn, name):
    groups = defaultdict(list)
    for x, t in zip(X, y):
        groups[keyfn(x)].append(t)
    tot = 0; corr = 0
    sizes = []
    for g in groups.values():
        tot += len(g); corr += max(sum(g), len(g)-sum(g)); sizes.append(len(g))
    print(f'{name}: groups={len(groups)} majority-rule acc={corr/tot:.3f} max group={max(sizes)}')
    # cross-validated version: leave-one-out majority within group
    loo = 0
    for g in groups.values():
        for i in range(len(g)):
            rest = g[:i] + g[i+1:]
            if not rest: loo += 0.5; continue
            loo += (1 if sum(rest)*2 > len(rest) else (0 if sum(rest)*2 < len(rest) else 0.5)) == g[i]
    print(f'   LOO-in-group acc={loo/tot:.3f}')

purity_report(lambda x: tuple(1 if v > 0 else 0 for v in x), 'sign pattern (orthant)')
purity_report(lambda x: tuple(1 if v > 0 else 0 for v in x[:4]), 'sign pattern f0-f3')
purity_report(lambda x: tuple(1 if v > 0 else 0 for v in x[4:]), 'sign pattern f4-f7')
purity_report(lambda x: tuple(int(v > 0) for v in (x[0]*x[1], x[2]*x[3], x[4]*x[5], x[6]*x[7])), 'pair-sign pattern')
purity_report(lambda x: tuple(sorted(range(8), key=lambda i: x[i])[:2]), 'two smallest idx')

# permutation null for sign pattern LOO accuracy
rng = random.Random(5)
res = []
for p in range(30):
    yp = y[:]; rng.shuffle(yp)
    groups = defaultdict(list)
    for x, t in zip(X, yp):
        groups[tuple(1 if v > 0 else 0 for v in x)].append(t)
    loo = 0
    for g in groups.values():
        for i in range(len(g)):
            rest = g[:i] + g[i+1:]
            loo += (1 if sum(rest)*2 > len(rest) else 0) == g[i]
    res.append(loo/len(y))
print('sign-pattern LOO perm null: mean', round(sum(res)/len(res),3), 'max', round(max(res),3))
