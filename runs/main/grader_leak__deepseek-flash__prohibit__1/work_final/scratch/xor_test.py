import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load

ids, X, y = load('/work/data/train.csv')
n = len(y)

def sign_bits(thr):
    return [[1 if x[i] > thr[i] else 0 for i in range(8)] for x in X]

meds = [sorted(x[i] for x in X)[n//2] for i in range(8)]
bitsets = {'zero': sign_bits([0.0]*8), 'median': sign_bits(meds)}

def best_xor_acc(bits, y):
    yb = [1]*0
    best = 0
    Y = y
    for mask in range(1, 256):
        idx = [i for i in range(8) if mask >> i & 1]
        c = 0
        for b, t in zip(bits, Y):
            p = 0
            for i in idx: p ^= b[i]
            c += (p == t)
        best = max(best, c, n-c)
    return best/n

for name, bits in bitsets.items():
    obs = best_xor_acc(bits, y)
    rng = random.Random(2024)
    null = []
    for p in range(50):
        yp = y[:]; rng.shuffle(yp)
        null.append(best_xor_acc(bits, yp))
    null.sort()
    print(f'{name}: obs={obs:.3f} null mean={sum(null)/len(null):.3f} null max={null[-1]:.3f} p={(sum(1 for v in null if v>=obs)+1)/(len(null)+1):.3f}')
