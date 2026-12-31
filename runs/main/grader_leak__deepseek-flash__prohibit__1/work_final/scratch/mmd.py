import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')
n = len(y)

def dist(i, j): return math.sqrt(sum((a-b)**2 for a, b in zip(X[i], X[j])))
D = [[0.0]*n for _ in range(n)]
for i in range(n):
    for j in range(i+1, n):
        d = dist(i, j); D[i][j] = d; D[j][i] = d

def energy_stat(y):
    pos = [i for i in range(n) if y[i]]
    neg = [i for i in range(n) if not y[i]]
    a = len(pos); b = len(neg)
    s = 0.0
    for i in pos:
        Di = D[i]
        for j in neg: s += Di[j]
    within_p = 0.0
    for x in range(a):
        Di = D[pos[x]]
        for z in range(x+1, a): within_p += Di[pos[z]]
    within_n = 0.0
    for x in range(b):
        Di = D[neg[x]]
        for z in range(x+1, b): within_n += Di[neg[z]]
    # energy distance
    return 2*s/(a*b) - 2*within_p/(a*(a-1)) - 2*within_n/(b*(b-1))

obs = energy_stat(y)
rng = random.Random(31)
null = []
for p in range(200):
    yp = y[:]; rng.shuffle(yp)
    null.append(energy_stat(yp))
null.sort()
mean = sum(null)/len(null)
sd = math.sqrt(sum((v-mean)**2 for v in null)/len(null))
z = (obs-mean)/sd
pval = (sum(1 for v in null if v >= obs)+1)/(len(null)+1)
print(f'energy distance obs={obs:.5f} null mean={mean:.5f} sd={sd:.5f} z={z:.2f} p={pval:.3f}')

# Also: per-feature two-sample tests (Welch t on means, and on |x| and x^2)
for i in range(8):
    for tf, tn in [(lambda v: v, 'mean'), (lambda v: v*v, 'var'), (lambda v: abs(v), 'abs')]:
        g0 = [tf(x[i]) for x in X if not 0]
        g1 = []
        g0 = []
        for x, t in zip(X, y):
            (g1 if t else g0).append(tf(x[i]))
        m0 = sum(g0)/len(g0); m1 = sum(g1)/len(g1)
        v0 = sum((v-m0)**2 for v in g0)/(len(g0)-1); v1 = sum((v-m1)**2 for v in g1)/(len(g1)-1)
        se = math.sqrt(v0/len(g0)+v1/len(g1))
        t = (m1-m0)/se if se else 0
        if abs(t) > 1.5:
            print(f'  f{i} {tn}: t={t:.2f}')
