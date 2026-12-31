import csv, sys
sys.path.insert(0,'sandbox')
from ml import read, knn_cv, tree_cv, krr_cv
ids,X,y=read('data/train.csv')
Xs=[sorted(x) for x in X]
Xa=[sorted([abs(v) for v in x]) for x in X]
for name,F in [('sorted',Xs),('abs-sorted',Xa)]:
    print(name,'knn5',round(knn_cv(F,y,mink=5),3),'tree4',round(tree_cv(F,y,md=4),3),
          'krr .1/.01',round(krr_cv(F,y,0.1,0.01),3),'krr .25/.1',round(krr_cv(F,y,0.25,0.1),3))
