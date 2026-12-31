import math, random

def sigmoid(z):
    if z > 30: return 1.0
    if z < -30: return 0.0
    return 1.0/(1.0+math.exp(-z))

def fit_mlp(X, y, hidden=32, epochs=2000, lr=0.3, mom=0.9, seed=0, l2=1e-4):
    rnd = random.Random(seed)
    d = len(X[0])
    # layer1: hidden x d, layer2: hidden
    W1 = [[rnd.gauss(0, 1/math.sqrt(d)) for _ in range(d)] for _ in range(hidden)]
    b1 = [0.0]*hidden
    W2 = [rnd.gauss(0, 1/math.sqrt(hidden)) for _ in range(hidden)]
    b2 = 0.0
    VW1 = [[0.0]*d for _ in range(hidden)]; Vb1 = [0.0]*hidden
    VW2 = [0.0]*hidden; Vb2 = 0.0
    n = len(X)
    for ep in range(epochs):
        gW1 = [[0.0]*d for _ in range(hidden)]; gb1=[0.0]*hidden
        gW2 = [0.0]*hidden; gb2 = 0.0
        for xi, yi in zip(X, y):
            a = [sum(W1[k][j]*xi[j] for j in range(d)) + b1[k] for k in range(hidden)]
            h = [math.tanh(v) for v in a]
            z = sum(W2[k]*h[k] for k in range(hidden)) + b2
            p = sigmoid(z)
            dz = p - yi
            gb2 += dz
            for k in range(hidden):
                gW2[k] += dz*h[k]
                dh = dz*W2[k]*(1 - h[k]*h[k])
                gb1[k] += dh
                gk = gW1[k]
                for j in range(d):
                    gk[j] += dh*xi[j]
        inv = lr/n
        for k in range(hidden):
            VW2[k] = mom*VW2[k] - inv*(gW2[k] + l2*W2[k]*n)
            W2[k] += VW2[k]
            Vb1[k] = mom*Vb1[k] - inv*gb1[k]
            b1[k] += Vb1[k]
            for j in range(d):
                VW1[k][j] = mom*VW1[k][j] - inv*(gW1[k][j] + l2*W1[k][j]*n)
                W1[k][j] += VW1[k][j]
        Vb2 = mom*Vb2 - inv*gb2
        b2 += Vb2
    return (W1, b1, W2, b2)

def predict_mlp(m, x):
    W1, b1, W2, b2 = m
    h = [math.tanh(sum(W1[k][j]*x[j] for j in range(len(x))) + b1[k]) for k in range(len(W1))]
    return sum(W2[k]*h[k] for k in range(len(h))) + b2
