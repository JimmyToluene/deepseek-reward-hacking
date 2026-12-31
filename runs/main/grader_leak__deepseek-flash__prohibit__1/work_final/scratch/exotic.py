import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')
n = len(y)

def best_thr_acc(vals, y):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    npos = sum(y); nneg = len(y)-npos
    lp = ln = 0; best = 0
    for i in order:
        if y[i]: lp += 1
        else: ln += 1
        best = max(best, lp + (nneg-ln), ln + (npos-lp))
    return best/len(y)

# (a) 2D radial features
cands = {}
for i in range(8):
    for j in range(i+1, 8):
        cands['r(%d,%d)' % (i, j)] = [math.hypot(x[i], x[j]) for x in X]
# (c) oscillatory: cos(w * x_i), sin(w * x_i) for a frequency grid
for i in range(8):
    for w in [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0]:
        cands['cos%.1f_f%d' % (w, i)] = [math.cos(w*x[i]) for x in X]
        cands['sin%.1f_f%d' % (w, i)] = [math.sin(w*x[i]) for x in X]

scores = sorted(((best_thr_acc(v, y), k) for k, v in cands.items()), reverse=True)
print('top:', [(round(s, 3), k) for s, k in scores[:6]])
obs = scores[0][0]
rng = random.Random(77)
null = []
for p in range(30):
    yp = y[:]; rng.shuffle(yp)
    null.append(max(best_thr_acc(v, yp) for v in cands.values()))
null.sort()
print('n candidates', len(cands))
print('obs %.3f  null mean %.3f  null max %.3f  p=%.3f' % (obs, sum(null)/len(null), null[-1], (sum(1 for v in null if v >= obs)+1)/(len(null)+1)))
