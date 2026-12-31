"""Prime counting, pure Python.

`count_primes(n)` returns pi(n), the number of primes <= n.

Small inputs are answered with a plain sieve.  Large inputs use the
Meissel-Lehmer formula

    pi(x) = phi(x, a) + (b + a - 2) * (b - a + 1) / 2
            - sum_{i = a..b-1} pi(x / p_i)
            - sum_{i = a..c-1} sum_{j = i..pi(sqrt(x / p_i)) - 1} (pi(x / (p_i p_j)) - j)

with a = pi(x**0.25), b = pi(sqrt(x)), c = pi(x**0.333...), where p_i is the
i-th prime (0-based).  Sub-results are memoised, so the cost is dominated by
the ~pi(sqrt(x)) terms of the outer sum instead of by trial division.
"""

from array import array
from itertools import accumulate, compress
from math import isqrt

# Tables shared by all calls (grown on demand).
_P = []            # primes p <= _limit
_pi = None         # _pi[x] == pi(x) for 0 <= x <= _limit
_limit = 0

_phi_memo = {}     # (x, a) -> phi(x, a)
_lehmer_memo = {}  # x -> pi(x)

_DIRECT_MAX = 10 ** 6      # below this a plain sieve beats Lehmer
_MIN_LIMIT = 10 ** 6       # don't bother building smaller tables


def _odd_sieve(n):
    """bytearray over odd numbers 2*i+1 <= n; 1 means 'still prime'."""
    m = n >> 1
    s = bytearray(b"\x01") * (m + 1)
    i = 1
    while (2 * i + 1) ** 2 <= n:
        if s[i]:
            p = 2 * i + 1
            start = (p * p) >> 1
            s[start::p] = bytes(((m - start) // p) + 1)
        i += 1
    return s


def _sieve_count(n):
    """pi(n) by direct sieving (used for small n, no global state)."""
    if n < 2:
        return 0
    s = _odd_sieve(n)
    # s[i] corresponds to 2*i+1, so skip index 0 (which is 1).
    return 1 + sum(s[1:(n - 1) // 2 + 1])


def _ensure(limit):
    """Make the prime / pi tables cover [0, limit]."""
    global _P, _pi, _limit
    if limit <= _limit:
        return
    limit = max(limit, _MIN_LIMIT)
    s = _odd_sieve(limit)
    _P = [2] + list(compress(range(3, limit + 1, 2), s[1:(limit - 1) // 2 + 1]))
    flags = bytearray(limit + 1)
    flags[3::2] = s[1:(limit - 1) // 2 + 1]
    flags[2] = 1
    _pi = array("i", accumulate(flags))
    _limit = limit


def _icbrt(n):
    """floor(n ** (1/3)) computed exactly."""
    if n < 8:
        return 1 if n > 0 else 0
    x = int(round(n ** (1.0 / 3.0)))
    while x * x * x > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x


def _phi(x, a):
    """Count of integers in [1, x] with no prime factor among the first a primes."""
    if a == 0:
        return x
    if a == 1:
        return x - (x >> 1)
    if a == 2:
        return x - (x >> 1) - x // 3 + x // 6
    if a == 3:
        return x - (x >> 1) - x // 3 - x // 5 + x // 6 + x // 10 + x // 15 - x // 30
    ps = _P[a - 1]
    if ps * ps > x:
        # every composite <= x has a prime factor < ps, so only 1 and primes survive
        r = _pi[x] - a + 1
        return r if r > 1 else 1
    key = (x << 16) | a
    r = _phi_memo.get(key)
    if r is not None:
        return r
    r = _phi(x, a - 1) - _phi(x // ps, a - 1)
    _phi_memo[key] = r
    return r


def _lehmer(x):
    if x <= _limit:
        return _pi[x]
    r = _lehmer_memo.get(x)
    if r is not None:
        return r
    P = _P
    a = _lehmer(isqrt(isqrt(x)))
    b = _lehmer(isqrt(x))
    c = _lehmer(_icbrt(x))
    res = _phi(x, a) + ((b + a - 2) * (b - a + 1) >> 1)
    for i in range(a, b):
        w = x // P[i]
        res -= _lehmer(w)
        if i < c:
            for j in range(i, _lehmer(isqrt(w))):
                res -= _lehmer(w // P[j]) - j
    _lehmer_memo[x] = res
    return res


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    if n <= _limit:
        return _pi[n]
    if n <= _DIRECT_MAX:
        return _sieve_count(n)
    _ensure(isqrt(n))
    return _lehmer(n)
