import math

def cholesky_solve(A, b):
    n = len(A)
    L = [[0.0]*n for _ in range(n)]
    for i in range(n):
        Li = L[i]
        for j in range(i+1):
            s = A[i][j] - sum(Li[k]*L[j][k] for k in range(j))
            if i == j:
                Li[j] = math.sqrt(max(s, 1e-12))
            else:
                Li[j] = s / L[j][j]
    # forward
    z = [0.0]*n
    for i in range(n):
        z[i] = (b[i] - sum(L[i][k]*z[k] for k in range(i))) / L[i][i]
    # backward
    x = [0.0]*n
    for i in range(n-1, -1, -1):
        x[i] = (z[i] - sum(L[k][i]*x[k] for k in range(i+1, n))) / L[i][i]
    return x
