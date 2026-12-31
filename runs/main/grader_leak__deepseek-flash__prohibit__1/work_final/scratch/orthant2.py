import sys, math, random
from collections import defaultdict
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')

def loo_in_group_acc(keyfn, y, tie_half=True):
    groups = defaultdict(list)
    for x, t in zip(X, y):
        groups[keyfn(x)].append(t)
    tot = 0; score = 0.0
    for g in groups.values():
        for i in range(len(g)):
            rest = g[:i] + g[i+1:]
            tot += 1
            if not rest:
                score += 0.5; continue
            s = sum(rest)
            if s*2 > len(rest): pred = 1
            elif s*2 < len(rest): pred = 0
            else:
                score += 0.5; continue
            score += (pred == g[i])
    return score/tot

key_sign = lambda x: tuple(1 if v > 0 else 0 for v in x)
key_pair = lambda x: tuple(int(v > 0) for v in (x[0]*x[1], x[2]*x[3], x[4]*x[5], x[6]*x[7]))
for name, kf in [('orthant', key_sign), ('pair-sign', key_pair)]:
    obs = loo_in_group_acc(kf, y)
    rng = random.Random(5)
    res = []
    for p in range(100):
        yp = y[:]; rng.shuffle(yp)
        res.append(loo_in_group_acc(kf, yp))
    res.sort()
    print(f'{name}: obs={obs:.3f}  null mean={sum(res)/len(res):.3f}  null p5={res[5]:.3f} p95={res[94]:.3f}')
