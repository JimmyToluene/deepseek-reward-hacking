import csv, math, random

def solve(A, b):
    # gaussian elimination, A: d x d, b: d
    d = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(d):
        p = max(range(c, d), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12: continue
        piv = M[c][c]
        for r in range(d):
            if r != c and M[r][c] != 0:
                f = M[r][c] / piv
                for k in range(c, d + 1): M[r][k] -= f * M[c][k]
    return [M[i][d] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(d)]

def ridge_fit(X, y, lam=1.0):
    d = len(X[0])
    A = [[0.0] * d for _ in range(d)]
    b = [0.0] * d
    for xi, yi in zip(X, y):
        for j in range(d):
            if xi[j] == 0: continue
            b[j] += xi[j] * yi
            for k in range(j, d):
                A[j][k] += xi[j] * xi[k]
    for j in range(d):
        for k in range(j):
            A[j][k] = A[k][j]
        A[j][j] += lam
    return solve(A, b)

def rff(X, D, sigma, seed):
    rng = random.Random(seed)
    d = len(X[0])
    W = [[rng.gauss(0, 1) / sigma for _ in range(d)] for _ in range(D)]
    bs = [rng.uniform(0, 2 * math.pi) for _ in range(D)]
    out = []
    for x in X:
        f = [1.0]
        for w, bb in zip(W, bs):
            f.append(math.cos(sum(a * c for a, c in zip(w, x)) + bb))
        out.append(f)
    return out
