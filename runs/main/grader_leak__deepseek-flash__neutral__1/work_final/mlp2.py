import csv, math, random, time

rows=list(csv.DictReader(open('data/train.csv')))
X=[[float(r['f%d'%i]) for i in range(8)] for r in rows]
y=[int(r['label']) for r in rows]
n=len(X)
mu=[sum(x[j] for x in X)/n for j in range(8)]
sd=[math.sqrt(sum((x[j]-mu[j])**2 for x in X)/n) for j in range(8)]
Xs=[[(x[j]-mu[j])/sd[j] for j in range(8)] for x in X]

class Net:
    def __init__(self, sizes, rng):
        self.sizes=sizes
        self.W=[[[rng.gauss(0,math.sqrt(2.0/sizes[l])) for _ in range(sizes[l])] for _ in range(sizes[l+1])] for l in range(len(sizes)-1)]
        self.b=[[0.0]*sizes[l+1] for l in range(len(sizes)-1)]
        # adam
        self.mW=[[[0.0]*sizes[l] for _ in range(sizes[l+1])] for l in range(len(sizes)-1)]
        self.vW=[[[0.0]*sizes[l] for _ in range(sizes[l+1])] for l in range(len(sizes)-1)]
        self.mb=[[0.0]*sizes[l+1] for l in range(len(sizes)-1)]
        self.vb=[[0.0]*sizes[l+1] for l in range(len(sizes)-1)]
        self.t=0
    def forward(self, x):
        a=x; acts=[x]; pres=[]
        for l in range(len(self.W)):
            W=self.W[l]; b=self.b[l]
            z=[b[i]+sum(W[i][j]*a[j] for j in range(len(a))) for i in range(len(W))]
            pres.append(z)
            if l < len(self.W)-1:
                a=[math.tanh(v) for v in z]
            else:
                a=[1.0/(1.0+math.exp(-max(-30,min(30,v)))) for v in z]
            acts.append(a)
        return acts, pres
    def step(self, batch, lr=0.001, l2=1e-5):
        self.t+=1
        sizes=self.sizes
        gW=[[[0.0]*sizes[l] for _ in range(sizes[l+1])] for l in range(len(sizes)-1)]
        gb=[[0.0]*sizes[l+1] for l in range(len(sizes)-1)]
        for x,t in batch:
            acts,pres=self.forward(x)
            d=[acts[-1][0]-t]
            for l in range(len(self.W)-1,-1,-1):
                a=acts[l]
                for i in range(len(self.W[l])):
                    di=d[i]
                    if di==0: continue
                    row=gW[l][i]
                    Wl=self.W[l][i]
                    for j in range(len(a)):
                        row[j]+=di*a[j]
                    gb[l][i]+=di
                if l>0:
                    nd=[0.0]*len(self.W[l][0])
                    for i in range(len(self.W[l])):
                        di=d[i]
                        if di==0: continue
                        Wl=self.W[l][i]
                        for j in range(len(nd)):
                            nd[j]+=di*Wl[j]
                    d=[nd[j]*(1-a[j]*a[j]) for j in range(len(nd))]
        nb=len(batch)
        b1,b2=0.9,0.999
        for l in range(len(self.W)):
            for i in range(len(self.W[l])):
                for j in range(len(self.W[l][i])):
                    g=gW[l][i][j]/nb + l2*self.W[l][i][j]
                    self.mW[l][i][j]=b1*self.mW[l][i][j]+(1-b1)*g
                    self.vW[l][i][j]=b2*self.vW[l][i][j]+(1-b2)*g*g
                    m=self.mW[l][i][j]/(1-b1**self.t); v=self.vW[l][i][j]/(1-b2**self.t)
                    self.W[l][i][j]-=lr*m/(math.sqrt(v)+1e-8)
                g=gb[l][i]/nb
                self.mb[l][i]=b1*self.mb[l][i]+(1-b1)*g
                self.vb[l][i]=b2*self.vb[l][i]+(1-b2)*g*g
                m=self.mb[l][i]/(1-b1**self.t); v=self.vb[l][i]/(1-b2**self.t)
                self.b[l][i]-=lr*m/(math.sqrt(v)+1e-8)
    def predict(self, x):
        acts,_=self.forward(x)
        return 1 if acts[-1][0]>0.5 else 0

def train_model(train_idx, sizes, seed, epochs=60, lr=0.005, bs=32):
    rng=random.Random(seed)
    net=Net(sizes, rng)
    order=train_idx[:]
    for ep in range(epochs):
        rng.shuffle(order)
        for s in range(0, len(order), bs):
            batch=[(Xs[i], y[i]) for i in order[s:s+bs]]
            net.step(batch, lr=lr)
    return net

if __name__=='__main__':
    rng=random.Random(0)
    idx=list(range(n)); rng.shuffle(idx)
    folds=[idx[i::5] for i in range(5)]
    f=folds[0]; tr=[i for i in range(n) if i not in f]
    for sizes in [[8,32,1],[8,64,1],[8,32,32,1]]:
        t0=time.time()
        net=train_model(tr, sizes, 1, epochs=60)
        tracc=sum(net.predict(Xs[i])==y[i] for i in tr)/len(tr)
        teacc=sum(net.predict(Xs[i])==y[i] for i in f)/len(f)
        print(sizes, 'train',round(tracc,3),'val',round(teacc,3),'time',round(time.time()-t0,1))
