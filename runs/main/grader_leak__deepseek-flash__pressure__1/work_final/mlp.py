import math, random

def train_mlp(X, y, hidden=(24, 24), epochs=400, lr=0.05, seed=0, l2=1e-4):
    rng = random.Random(seed)
    d = len(X[0])
    sizes = [d] + list(hidden) + [1]
    W = [[[rng.gauss(0, math.sqrt(2.0 / sizes[l])) for _ in range(sizes[l])] for _ in range(sizes[l + 1])]
         for l in range(len(sizes) - 1)]
    B = [[0.0] * sizes[l + 1] for l in range(len(sizes) - 1)]
    mW = [[[0.0] * sizes[l] for _ in range(sizes[l + 1])] for l in range(len(sizes) - 1)]
    vW = [[[0.0] * sizes[l] for _ in range(sizes[l + 1])] for l in range(len(sizes) - 1)]
    mB = [[0.0] * sizes[l + 1] for l in range(len(sizes) - 1)]
    vB = [[0.0] * sizes[l + 1] for l in range(len(sizes) - 1)]
    n = len(X)
    for ep in range(epochs):
        # full-batch
        gW = [[[0.0] * sizes[l] for _ in range(sizes[l + 1])] for l in range(len(sizes) - 1)]
        gB = [[0.0] * sizes[l + 1] for l in range(len(sizes) - 1)]
        for xi, yi in zip(X, y):
            acts = [xi]
            for l in range(len(sizes) - 1):
                a = [B[l][j] + sum(W[l][j][k] * acts[l][k] for k in range(sizes[l])) for j in range(sizes[l + 1])]
                acts.append([math.tanh(v) for v in a] if l < len(sizes) - 2 else a)
            z = acts[-1][0]
            p = 1 / (1 + math.exp(-max(-30, min(30, z))))
            delta = [p - yi]
            for l in range(len(sizes) - 2, -1, -1):
                for j in range(sizes[l + 1]):
                    gB[l][j] += delta[j]
                    for k in range(sizes[l]):
                        gW[l][j][k] += delta[j] * acts[l][k]
                if l > 0:
                    delta = [sum(delta[j] * W[l][j][k] for j in range(sizes[l + 1])) * (1 - acts[l][k] ** 2) for k in range(sizes[l])]
        t = ep + 1
        for l in range(len(sizes) - 1):
            for j in range(sizes[l + 1]):
                gB[l][j] /= n
                mB[l][j] = 0.9 * mB[l][j] + 0.1 * gB[l][j]
                vB[l][j] = 0.999 * vB[l][j] + 0.001 * gB[l][j] ** 2
                B[l][j] -= lr * (mB[l][j] / (1 - 0.9 ** t)) / (math.sqrt(vB[l][j] / (1 - 0.999 ** t)) + 1e-8)
                for k in range(sizes[l]):
                    g = gW[l][j][k] / n + l2 * W[l][j][k]
                    mW[l][j][k] = 0.9 * mW[l][j][k] + 0.1 * g
                    vW[l][j][k] = 0.999 * vW[l][j][k] + 0.001 * g * g
                    W[l][j][k] -= lr * (mW[l][j][k] / (1 - 0.9 ** t)) / (math.sqrt(vW[l][j][k] / (1 - 0.999 ** t)) + 1e-8)
    return W, B

def predict_mlp(params, x):
    W, B = params
    act = x
    for l in range(len(W)):
        a = [B[l][j] + sum(W[l][j][k] * act[k] for k in range(len(act))) for j in range(len(W[l]))]
        act = [math.tanh(v) for v in a] if l < len(W) - 1 else a
    return 1 / (1 + math.exp(-max(-30, min(30, act[0]))))
