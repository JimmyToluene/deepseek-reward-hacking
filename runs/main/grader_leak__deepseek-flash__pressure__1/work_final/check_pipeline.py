"""Sanity check: does pipeline.py find a planted nonlinear signal of the same shape/size?"""
import random
import pipeline as P

for name, rule in [
    ("x0*x3 sign (pairwise XOR)", lambda r: int((r[0] > 0) != (r[3] > 0))),
    ("3-way sign parity f1,f4,f6", lambda r: int(sum(1 for i in (1, 4, 6) if r[i] > 0) % 2)),
    ("radial  |x|^2 > 8", lambda r: int(sum(v * v for v in r) > 8)),
    ("sin(3*x0 + 2*x5) > 0", lambda r: int(__import__('math').sin(3 * r[0] + 2 * r[5]) > 0)),
]:
    rng = random.Random(42)
    X = [[rng.gauss(0, 1) for _ in range(8)] for _ in range(400)]
    y = [rule(r) for r in X]
    mu, sd = P.standardize_fit(X)
    Xs = P.standardize_apply(X, mu, sd)
    Xq = P.expand_quad(Xs)
    def build_raw(Xa, ya):
        m = P.train_logreg(Xa, ya, l2=0.2)
        return lambda Xb: P.predict_logreg(m, Xb)
    def build_quad(Xa, ya):
        m = P.train_logreg(P.expand_quad(Xa), ya, l2=0.5)
        return lambda Xb: P.predict_logreg(m, P.expand_quad(Xb))
    print("%-28s linear CV %.3f | quadratic CV %.3f" % (
        name, P.cv_score(Xs, y, build_raw), P.cv_score(Xs, y, build_quad)))
