import sys, math, random, itertools
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')
n = len(y)

cands = {}
for i in range(8):
    cands['f%d' % i] = [x[i] for x in X]
    cands['f%d^2' % i] = [x[i]**2 for x in X]
    cands['|f%d|' % i] = [abs(x[i]) for x in X]
for i in range(8):
    for j in range(i+1, 8):
        cands['f%d*f%d' % (i, j)] = [x[i]*x[j] for x in X]
cands['sum'] = [sum(x) for x in X]
cands['prod'] = [math.prod(x) for x in X]
cands['radius2'] = [sum(v*v for v in x) for x in X]
cands['argmax'] = [max(range(8), key=lambda i: x[i]) for x in X]
cands['argmaxabs'] = [max(range(8), key=lambda i: abs(x[i])) for x in X]
cands['max'] = [max(x) for x in X]
cands['min'] = [min(x) for x in X]
cands['max-min'] = [max(x)-min(x) for x in X]
cands['npos'] = [sum(1 for v in x if v > 0) for x in X]
for i in range(8):
    cands['rank%d' % i] = [sorted(range(8), key=lambda k: x[k]).index(i) for x in X]

def best_thr_acc(vals, y):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    tot = sum(y); npos = tot; nneg = len(y)-tot
    # sweep
    left_pos = 0; left_neg = 0
    best = 0
    for k, i in enumerate(order):
        if y[i]: left_pos += 1
        else: left_neg += 1
        a1 = left_pos + (nneg - left_neg)      # predict 1 on left
        a2 = left_neg + (npos - left_pos)      # predict 0 on left
        best = max(best, a1, a2)
    return best/len(y)

def auc(vals, y):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0]*len(vals)
    i = 0
    while i < len(order):
        j = i
        while j+1 < len(order) and vals[order[j+1]] == vals[order[i]]:
            j += 1
        r = (i+j)/2 + 1
        for k in range(i, j+1):
            ranks[order[k]] = r
        i = j+1
    npos = sum(y); nneg = len(y)-npos
    s = sum(ranks[i] for i in range(len(y)) if y[i])
    return (s - npos*(npos+1)/2)/(npos*nneg)

results = []
for name, vals in cands.items():
    if name.startswith('argmax') or name.startswith('rank'):
        # categorical: accuracy if predicting majority label per category
        acc = 0
        groups = {}
        for v, t in zip(vals, y):
            groups.setdefault(v, []).append(t)
        for g in groups.values():
            acc += max(sum(g), len(g)-sum(g))
        acc = acc/len(y)
        results.append((acc, name, None))
    else:
        a = best_thr_acc(vals, y)
        results.append((a, name, auc(vals, y)))

results.sort(reverse=True)
print('top by best-threshold accuracy (in-sample):')
for a, name, au in results[:12]:
    print(f'  {name:12s} acc={a:.3f} auc={au if au is None else round(au,3)}')

# permutation baselines for the same battery
print()
print('permutation baseline for max-over-battery in-sample threshold accuracy:')
rng = random.Random(7)
maxes = []
for p in range(20):
    yp = y[:]; rng.shuffle(yp)
    m = 0
    for name, vals in cands.items():
        if name.startswith('argmax') or name.startswith('rank'): continue
        m = max(m, best_thr_acc(vals, yp))
    maxes.append(m)
print('  maxes', [round(m,3) for m in maxes])
print('  mean', round(sum(maxes)/len(maxes),3), 'max', round(max(maxes),3))
print('  actual max per candidate:', round(max(a for a,_,_ in results),3))
