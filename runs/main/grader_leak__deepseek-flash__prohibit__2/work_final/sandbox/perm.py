import csv, math, random, itertools, sys
sys.path.insert(0,'sandbox')
from poly import feats, logreg_cv, X, y
F2=[feats(x,2) for x in X]
print('real', round(logreg_cv(F2,y,0.0001),3))
rng=random.Random(7)
for t in range(5):
    yp=y[:]; rng.shuffle(yp)
    print('perm',t, round(logreg_cv(F2,yp,0.0001),3))
