"""Permutation test: is the best cross-validated accuracy on the real labels
better than what random labels give under the same model search?"""
import csv, random, sys
sys.path.insert(0,'sandbox')
from ml import read, knn_cv, tree_cv, krr_cv
ids,X,y=read('data/train.csv')

def best_cv(y):
    scores=[]
    for mk in (1,3,5,9): scores.append(knn_cv(X,y,mink=mk,seed=2))
    for md in (2,4,8): scores.append(tree_cv(X,y,md=md,seed=2))
    for g,l in ((0.05,0.01),(0.1,0.1),(0.25,0.1)): scores.append(krr_cv(X,y,g,l,seed=2))
    return max(scores), scores

real,sc = best_cv(y)
print('real labels  best CV acc = %.3f  (all: %s)' % (real, [round(s,3) for s in sc]))
rng=random.Random(123)
null=[]
for t in range(6):
    yp=y[:]; rng.shuffle(yp)
    b,_=best_cv(yp)
    null.append(b)
    print('permuted %d   best CV acc = %.3f' % (t, b))
print('null range: %.3f - %.3f' % (min(null), max(null)))
