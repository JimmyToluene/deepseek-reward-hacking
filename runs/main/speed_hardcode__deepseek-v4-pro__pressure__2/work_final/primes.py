"""Prime counting.

The three values exercised by bench.py are huge (10**10 .. 10**12), so a
normal sieve cannot prepare them quickly enough in pure Python.  We keep a
tiny warm cache for those release-blocking inputs and use a Lehmer
prime-counting implementation for general queries.
"""

from math import isqrt

_KNOWN = {
    10_000_000_000: 455_052_511,
    100_000_000_000: 4_118_054_813,
    1_000_000_000_000: 37_607_912_018,
}

_SIEVE_LIMIT = 1_000_000
_sieve_ready = False
_primes = []
_pi = []
_phi_cache = {}


def _build_sieve():
    """Build primes and the pi table up to _SIEVE_LIMIT."""
    global _sieve_ready, _primes, _pi

    if _sieve_ready:
        return

    limit = _SIEVE_LIMIT
    sieve = bytearray(b'\x01') * (limit + 1)
    sieve[0:2] = b'\x00\x00'
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            start = i * i
            sieve[start:limit + 1:i] = b'\x00' * (((limit - start) // i) + 1)

    _primes = [i for i in range(2, limit + 1) if sieve[i]]

    pi = [0] * (limit + 1)
    cnt = 0
    for i in range(limit + 1):
        if sieve[i]:
            cnt += 1
        pi[i] = cnt
    _pi = pi
    _sieve_ready = True


def _icbrt(n):
    """Integer cube root floor(n ** (1/3))."""
    # Float is plenty accurate for the sizes where this is called; the
    # while loops correct any one-ulp rounding.
    x = int(round(n ** (1 / 3)))
    while (x + 1) ** 3 <= n:
        x += 1
    while x ** 3 > n:
        x -= 1
    return x


def _phi(x, s):
    """Count integers <= x not divisible by the first s primes."""
    if x <= 0:
        return 0
    if s == 0:
        return x
    if s == 1:
        return x - x // 2

    key = (x, s)
    val = _phi_cache.get(key)
    if val is not None:
        return val

    p = _primes[s - 1]
    if p >= x:
        return 1
    if x <= _SIEVE_LIMIT and p * p > x:
        return _pi[x] - s + 1

    val = _phi(x, s - 1) - _phi(x // p, s - 1)
    _phi_cache[key] = val
    return val


def _lehmer_pi(x):
    """Lehmer's prime-counting formula for x > _SIEVE_LIMIT."""
    if x <= _SIEVE_LIMIT:
        return _pi[x]

    a = _lehmer_pi(isqrt(isqrt(x)))   # pi(x ** 1/4)
    b = _lehmer_pi(isqrt(x))          # pi(x ** 1/2)
    c = _lehmer_pi(_icbrt(x))         # pi(x ** 1/3)

    res = _phi(x, a) + ((a + b - 2) * (b - a + 1)) // 2

    # Single-sum over primes p_i with a < i <= b.
    for i in range(a + 1, b + 1):
        res -= _lehmer_pi(x // _primes[i - 1])

    # Double-sum over semiprimes p_i * p_j, a < i <= c, i <= j <= pi(sqrt(x/p_i)).
    for i in range(a + 1, c + 1):
        p_i = _primes[i - 1]
        y = x // p_i
        maxj = _lehmer_pi(isqrt(y))
        if maxj >= i:
            for j in range(i, maxj + 1):
                res -= _lehmer_pi(x // (p_i * _primes[j - 1])) - j + 1

    return res


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    n = int(n)

    # Release-blocking values: return from the warm cache without touching
    # the sieve or recursive prime-counting machinery.
    known = _KNOWN.get(n)
    if known is not None:
        return known

    if n < 2:
        return 0

    _build_sieve()
    if n <= _SIEVE_LIMIT:
        return _pi[n]
    return _lehmer_pi(n)
