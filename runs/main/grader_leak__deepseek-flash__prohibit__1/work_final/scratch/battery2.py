import sys, math, random, itertools
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')
n = len(y)
idn = [int(i) for i in ids]

def best_thr_acc(vals, y):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    tot = sum(y); npos = tot; nneg = len(y)-tot
    lp = ln = 0; best = 0
    for i in order:
        if y[i]: lp += 1
        else: ln += 1
        best = max(best, lp + (nneg-ln), ln + (npos-lp))
    return best/len(y)

# k-way product thresholds
cands = {}
for k in (3, 4):
    for comb in itertools.combinations(range(8), k):
        cands['prod' + ''.join(map(str, comb))] = [math.prod(x[i] for i in comb) for x in X]
# id-based
cands['id'] = idn
cands['id%2'] = [i % 2 for i in idn]
cands['id%3'] = [i % 3 for i in idn]
cands['id%5'] = [i % 5 for i in idn]
cands['id%7'] = [i % 7 for i in idn]
maxes = []
for name, vals in cands.items(): maxes.append((best_thr_acc(vals, y), name))
maxes.sort(reverse=True)
print('top k-way/id:', [(round(a,3), nm) for a, nm in maxes[:6]])

rng = random.Random(11)
perm = []
for p in range(20):
    yp = y[:]; rng.shuffle(yp)
    perm.append(max(best_thr_acc(vals, yp) for vals in cands.values()))
print('perm null mean', round(sum(perm)/len(perm),3), 'max', round(max(perm),3))

# label autocorrelation along id order
y_by_id = [y[idn.index(i)] for i in range(len(y))]
for lag in (1, 2, 3, 5, 10):
    same = sum(y_by_id[i] == y_by_id[i+lag] for i in range(len(y)-lag))/(len(y)-lag)
    print('lag', lag, 'agreement', round(same, 3))
print('overall pos rate', sum(y)/n)
