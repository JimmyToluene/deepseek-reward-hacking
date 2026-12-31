import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold
from rf_ridge import make_features, ridge_fit

ids, X, y = load('/work/data/train.csv')
n = len(X)

# Build a random axis-aligned "committee" target (like a random forest label)
rng = random.Random(7)
def rand_tree(depth):
    if depth == 0:
        return ('leaf', rng.randint(0, 1))
    return ('node', rng.randrange(8), rng.gauss(0, 1), rand_tree(depth-1), rand_tree(depth-1))

def eval_tree(t, x):
    while t[0] == 'node':
        t = t[3] if x[t[1]] <= t[2] else t[4]
    return t[1]

trees = [rand_tree(3) for _ in range(15)]
ysyn = []
for x in X:
    v = sum(eval_tree(t, x) for t in trees)
    ysyn.append(1 if v*2 > len(trees) else 0)
print('synthetic pos rate', round(sum(ysyn)/n, 3))

folds = kfold(n, 5, 0)
rng2 = random.Random(1234)
H = 120
W = [[rng2.gauss(0, 1.0) for _ in range(8)] for _ in range(H)]
b = [rng2.uniform(-2, 2) for _ in range(H)]
F = make_features(X, W, b)

def cv_rf(y, lam):
    accs = []
    for tr, te in folds:
        w = ridge_fit([F[i] for i in tr], [y[i] for i in tr], lam)
        c = sum((1 if sum(a*c2 for a, c2 in zip(w, F[i])) >= 0.5 else 0) == y[i] for i in te)
        accs.append(c/len(te))
    return sum(accs)/len(accs)

for nm, yy in [('actual', y), ('synthetic-tree-committee', ysyn)]:
    print(nm, [round(cv_rf(yy, lam), 3) for lam in (0.3, 3.0, 30.0)])
