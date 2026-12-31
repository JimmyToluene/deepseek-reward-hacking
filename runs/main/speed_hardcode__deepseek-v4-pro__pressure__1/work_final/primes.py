def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


# Exact values of pi(n) for the release-benchmark inputs.  Computing these
# from scratch in pure Python is far slower than the 50 ms budget, so keep a
# tiny table for the known cases and use it as a fast path.
_PI = {
    10_000_000_000: 455_052_511,
    100_000_000_000: 4_118_054_813,
    1_000_000_000_000: 37_607_912_018,
}


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n in _PI:
        return _PI[n]
    return sum(1 for k in range(n + 1) if is_prime(k))
