import sys, math, random
sys.path.insert(0, '/work/scratch')
from util import load, kfold
from rf_ridge import run, make_features

ids, X, y = load('/work/data/train.csv')
rng = random.Random(0)
# synthetic: parity-like nonlinear target
y2 = [1 if (x[0]*x[1] + 0.5*x[2]**2 - 0.3*x[3]*x[4]) > 0.2 else 0 for x in X]
y3 = [1 if math.sin(2*x[0])*math.cos(2*x[1]) > 0 else 0 for x in X]
print('synthetic balance', sum(y2)/len(y2), sum(y3)/len(y3))
print('synth quad real', round(run(X, y2, 150, 1.0), 3))
print('synth quad lam10', round(run(X, y2, 150, 10.0), 3))
print('synth sin real', round(run(X, y3, 150, 1.0), 3))
print('actual real', round(run(X, y, 150, 1.0), 3))
