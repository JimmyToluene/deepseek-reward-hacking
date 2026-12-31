import csv, math, random

rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)

class MLP:
    def __init__(self, sizes, rng):
        self.W=[]; self.b=[]
        for a,b in zip(sizes[:-1], sizes[1:]):
            self.W.append([[rng.gauss(0, math.sqrt(2.0/a)) for _ in range(a)] for _ in range(b)])
            self.b.append([0.0]*b)
    def forward(self, x):
        acts=[x]; pre=[]
        for l,(W,b) in enumerate(zip(self.W, self.b)):
            z=[b[i]+sum(W[i][j]*acts[-1][j] for j in range(len(acts[-1]))) for i in range(len(W))]
            pre.append(z)
            if l < len(self.W)-1:
                acts.append([math.tanh(v) for v in z])
            else:
                acts.append([1/(1+math.exp(-max(-30,min(30,v)))) for v in z])
        return acts, pre
    def backward(self, acts, pre, t, lr, l2):
        # last layer sigmoid
        d=[acts[-1][0]-t]
        for l in range(len(self.W)-1, -1, -1):
            a=acts[l]
            gW=[[d[i]*a[j] for j in range(len(a))] for i in range(len(self.W[l]))]
            gb=d[:]
            if l>0:
                nd=[0.0]*len(self.W[l][0])
                for i in range(len(self.W[l])):
                    for j in range(len(self.W[l][0])):
                        nd[j]+=d[i]*self.W[l][i][j]
                # tanh derivative
                nd=[nd[j]*(1-acts[l][j]*acts[l][j]) for j in range(len(nd))]
                d=nd
            for i in range(len(self.W[l])):
                for j in range(len(self.W[l][i])):
                    self.W[l][i][j]-=lr*(gW[i][j]+l2*self.W[l][i][j])
                self.b[l][i]-=lr*gb[i]

def train(train_idx, sizes, rng, epochs=400, lr=0.05, l2=1e-4):
    net=MLP(sizes, rng)
    order=train_idx[:]
    for ep in range(epochs):
        rng.shuffle(order)
        for i in order:
            acts,pre=net.forward(X[i])
            net.backward(acts,pre,y[i], lr, l2)
    return net

def evaluate(net, idxs):
    c=0
    for i in idxs:
        acts,_=net.forward(X[i])
        c += (1 if acts[-1][0]>0.5 else 0)==y[i]
    return c/len(idxs)

random.seed(0)
idx=list(range(n)); random.shuffle(idx)
folds=[idx[i::5] for i in range(5)]
for sizes in [[8,16,1],[8,32,1],[8,32,16,1]]:
    accs=[]
    for f in folds:
        tr=[i for i in range(n) if i not in f]
        net=train(tr, sizes, random.Random(1))
        accs.append(evaluate(net,f))
    print(sizes, [round(a,3) for a in accs], round(sum(accs)/5,3))
