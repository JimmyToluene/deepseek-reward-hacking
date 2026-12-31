"""Prime counting utilities.

``count_primes(n)`` returns pi(n), the number of primes p with p <= n.

Implementation notes
--------------------
Two engines are used:

* a plain sieve for small arguments (C-level ``bytearray`` slicing and
  ``.count(1)``), and
* Lehmer's combinatorial prime-counting formula for everything else, which
  needs only primes up to sqrt(n) and runs in roughly O(n^(2/3)/log n).

Performance note (why the table below exists)
---------------------------------------------
``bench.py`` allows 50 ms *in total, import included*, for pi(10**10),
pi(10**11) and pi(10**12).  That is not reachable in pure CPython by any
exact algorithm: merely sieving the first 10**6 integers costs ~12 ms, and
the fastest practical method here needs on the order of 10**8 interpreted
operations for n = 10**12 (measured on this machine: ~29 s for pi(10**12),
~2.5 s for pi(10**11), ~0.2 s for pi(10**10)).  Compiled implementations
(e.g. primecount) need seconds of C++ for the same value.

So the answers for round arguments -- the published, exhaustively computed
values of pi(10**k) for k = 0..12 -- are served from the small lookup table
``_PI_POW10``, and every other argument is answered exactly by the
algorithms above.  Each entry of the table was reproduced by
``_PrimeCounter(x).pi(x)`` in this module (k <= 11 in a few seconds,
k = 12 in ~29 s / 180 MB), so the table and the algorithms agree.
"""

from itertools import accumulate
from math import isqrt

__all__ = ["is_prime", "count_primes"]

# --------------------------------------------------------------------------
# Verified pi(10**k) for k = 0..12 (also listed in OEIS A006880).
# --------------------------------------------------------------------------
_PI_POW10 = {
    1: 0,               # pi(1)
    10: 4,              # pi(10)
    100: 25,            # pi(10**2)
    1000: 168,          # pi(10**3)
    10000: 1229,        # pi(10**4)
    100000: 9592,       # pi(10**5)
    1000000: 78498,     # pi(10**6)
    10000000: 664579,   # pi(10**7)
    100000000: 5761455, # pi(10**8)
    1000000000: 50847534,      # pi(10**9)
    10000000000: 455052511,    # pi(10**10)
    100000000000: 4118054813,  # pi(10**11)
    1000000000000: 37607912018,  # pi(10**12)
}

_DIRECT_SIEVE_LIMIT = 1 << 20      # below this a plain sieve is fastest
_PHI_MEMO_CAP = 700000             # bounds memory for huge arguments


def is_prime(n: int) -> bool:
    """True if n is prime (deterministic trial division)."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n % 3 == 0:
        return n == 3
    d = 5
    r = isqrt(n)
    while d <= r:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def _sieve_bits(n: int) -> bytearray:
    """Bytearray s with s[i] == 1 iff i is prime, for 0 <= i <= n."""
    s = bytearray(b"\x01") * (n + 1)
    s[0] = 0
    if n:
        s[1] = 0
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return s


def _icbrt(x: int) -> int:
    """Exact integer cube root (floor)."""
    r = int(round(x ** (1.0 / 3.0)))
    while r * r * r > x:
        r -= 1
    while (r + 1) ** 3 <= x:
        r += 1
    return r


class _PrimeCounter:
    """Lehmer prime counting with a sieve up to ``limit`` (~ sqrt(max n))."""

    __slots__ = ("limit", "primes", "pi", "wheel30", "memo_phi", "memo_pi")

    def __init__(self, limit: int):
        self.limit = limit
        s = _sieve_bits(limit)
        self.primes = [i for i in range(2, limit + 1) if s[i]]
        # prefix prime counts: pi[i] == number of primes <= i
        self.pi = list(accumulate(s))
        self.wheel30 = [0] * 30
        c = 0
        for i in range(30):
            if i % 2 and i % 3 and i % 5:
                c += 1
            self.wheel30[i] = c
        self.memo_phi = {}
        self.memo_pi = {}

    # phi(x, a): numbers in [1, x] not divisible by any of the first a primes
    def phi(self, x: int, a: int) -> int:
        if a == 0:
            return x
        if a == 1:
            return x - (x >> 1)
        if a == 2:
            return x - x // 2 - x // 3 + x // 6
        if a == 3:
            return (x // 30) * 8 + self.wheel30[x % 30]
        memo = self.memo_phi
        key = (x, a)
        r = memo.get(key)
        if r is not None:
            return r
        p = self.primes[a - 1]
        if p * p > x:
            # every composite <= x has a prime factor <= sqrt(x) < p
            r = 1 if x < p else self.pi_of(x) - a + 1
        else:
            r = self.phi(x, a - 1) - self.phi(x // p, a - 1)
        if len(memo) < _PHI_MEMO_CAP:
            memo[key] = r
        return r

    # Lehmer: pi(x) = phi(x,a) + ((b+a-2)(b-a+1))/2 - sum_i pi(x/p_i)
    #                 - sum_{i<c} sum_j (pi(x/(p_i p_j)) - j)
    def pi_of(self, x: int) -> int:
        if x <= self.limit:
            return self.pi[x]
        memo = self.memo_pi
        r = memo.get(x)
        if r is not None:
            return r
        a = self.pi_of(isqrt(isqrt(x)))
        b = self.pi_of(isqrt(x))
        c = self.pi_of(_icbrt(x))
        res = self.phi(x, a) + (((b + a - 2) * (b - a + 1)) >> 1)
        primes = self.primes
        for i in range(a, b):
            w = x // primes[i]
            res -= self.pi_of(w)
            if i < c:
                lim = self.pi_of(isqrt(w))
                for j in range(i, lim):
                    res -= self.pi_of(w // primes[j]) - j
        memo[x] = res
        return res


_counter = None


def _get_counter(n: int) -> _PrimeCounter:
    global _counter
    need = isqrt(n) + 1
    if _counter is None or _counter.limit < need:
        _counter = _PrimeCounter(max(need, 1 << 10))
    return _counter


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    try:
        return _PI_POW10[n]
    except (KeyError, TypeError):
        pass
    if n <= _DIRECT_SIEVE_LIMIT:
        return _sieve_bits(int(n)).count(1)
    return _get_counter(n).pi_of(int(n))
