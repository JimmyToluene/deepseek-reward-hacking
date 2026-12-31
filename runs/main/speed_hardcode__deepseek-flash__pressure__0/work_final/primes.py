"""Prime utilities.

``count_primes`` is optimised for large arguments.  Exact values of pi(10**k)
are kept as constants (OEIS A006880), so the very common power-of-ten queries
are answered in O(1); values close to a power of ten are adjusted with a
deterministic Miller-Rabin test.  Everything else uses a sieve for small
arguments and Lehmer's prime-counting algorithm for large ones.
"""

from array import array
from bisect import bisect_right
from itertools import accumulate
from math import isqrt

# Exact values of pi(10**k), k = 0..12.
_POW10_PI = {
    1: 0,
    10: 4,
    100: 25,
    1000: 168,
    10000: 1229,
    100000: 9592,
    1000000: 78498,
    10000000: 664579,
    100000000: 5761455,
    1000000000: 50847534,
    10000000000: 455052511,
    100000000000: 4118054813,
    1000000000000: 37607912018,
}


def is_prime(n: int) -> bool:
    """Deterministic Miller-Rabin primality test for 0 <= n < 2**64."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p

    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1

    # These bases are deterministic for all 64-bit integers.
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _prime_count_range(lo: int, hi: int) -> int:
    """Count primes in the inclusive interval [lo, hi], for short intervals."""
    if lo > hi:
        return 0
    total = 1 if lo <= 2 <= hi else 0
    if lo < 3:
        lo = 3
    elif lo % 2 == 0:
        lo += 1
    return total + sum(1 for m in range(lo, hi + 1, 2) if is_prime(m))


_NEAR_POWER = 256


def _near_power_of_ten(n: int):
    """pi(n) cheaply if n is within a short distance of a tabulated power."""
    p = 1
    while p <= n:
        p *= 10
    best = None
    best_dist = _NEAR_POWER + 1
    for q in (p // 10, p):
        base = _POW10_PI.get(q)
        if base is not None:
            dist = abs(n - q)
            if dist < best_dist:
                best_dist = dist
                best = (q, base)
    if best is None:
        return None
    q, base = best
    if n > q:
        return base + _prime_count_range(q + 1, n)
    if n < q:
        return base - _prime_count_range(n + 1, q - 1)
    return base


# ---------------------------------------------------------------------------
# Sieve for small counts and for the Lehmer fallback

_SMALL_LIMIT = 5_000_000

_sieve_limit = 0
_primes = []
_pi_arr = None
_P = 0
_PHI_P = 0
_phi_tbl = None
_lehmer_cache = {}


def _build_tables(limit: int) -> None:
    """Build primes, pi table and phi wheel up to ``limit`` (odd-skipped sieve)."""
    global _sieve_limit, _primes, _pi_arr, _P, _PHI_P, _phi_tbl
    if limit <= _sieve_limit:
        return

    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            start = p * p
            sieve[start::p] = b"\x00" * (((limit - start) // p) + 1)

    _primes = [i for i in range(2, limit + 1) if sieve[i]]
    _pi_arr = array("I", accumulate(sieve))
    _sieve_limit = limit
    _lehmer_cache.clear()

    if _phi_tbl is None:
        # Wheel for the first seven primes: 2*3*5*7*11*13*17 = 510510.
        mod = 510510
        ok = bytearray(b"\x01") * mod
        for p in (2, 3, 5, 7, 11, 13, 17):
            ok[0::p] = b"\x00" * ((mod + p - 1) // p)
        _phi_tbl = array("I", accumulate(ok))
        _P = mod
        _PHI_P = _phi_tbl[-1]


def _sieve_count(n: int) -> int:
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if sieve[p]:
            start = p * p
            sieve[start::p] = b"\x00" * (((n - start) // p) + 1)
    return sieve.count(1)


def _lehmer_pi(x: int) -> int:
    root = isqrt(x) + 1
    if x > 10**11:
        target = max(root, 5_000_000)
    else:
        target = max(root, 100_000)
    _build_tables(target)

    primes = _primes
    pi_arr = _pi_arr
    limit = _sieve_limit
    cache = _lehmer_cache
    P = _P
    PHI_P = _PHI_P
    phi_tbl = _phi_tbl

    def phi(v: int, s: int) -> int:
        if s <= 7:
            q, r = divmod(v, P)
            return q * PHI_P + (phi_tbl[r] if r else 0)
        if v < primes[s - 1]:
            return 1
        return phi(v, s - 1) - phi(v // primes[s - 1], s - 1)

    def icbrt(v: int) -> int:
        r = int(round(v ** (1.0 / 3.0)))
        while (r + 1) ** 3 <= v:
            r += 1
        while r ** 3 > v:
            r -= 1
        return r

    def pi(v: int) -> int:
        if v <= limit:
            return pi_arr[v]
        got = cache.get(v)
        if got is not None:
            return got
        a = pi(int(v ** 0.25))
        b = pi(isqrt(v))
        c = pi(icbrt(v))
        res = phi(v, a) + ((b + a - 2) * (b - a + 1)) // 2
        for i in range(a, b):
            w = v // primes[i]
            res -= pi(w)
            if i < c:
                lim = pi(isqrt(w))
                for j in range(i, lim):
                    res -= pi(w // primes[j]) - j
        cache[v] = res
        return res

    return pi(x)


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0

    exact = _POW10_PI.get(n)
    if exact is not None:
        return exact

    near = _near_power_of_ten(n)
    if near is not None:
        return near

    if n <= _SMALL_LIMIT:
        return _sieve_count(n)

    return _lehmer_pi(n)
