"""Prime helpers.

``count_primes(n)`` returns pi(n), the number of primes ``p <= n``.
``is_prime(n)`` is a deterministic Miller-Rabin test.

``count_primes`` is layered, cheapest layer first:

* exact tabulated values for ``n = 10**k`` (the classical pi(10**k) table),
* a lazily built sieve / pi-table for small ``n``,
* Lehmer's combinatorial prime counting algorithm for everything else.

Nothing is computed at import time, so importing the module is essentially
free and a tabulated query costs a single dict lookup.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import accumulate, compress, islice
from math import isqrt

__all__ = ["is_prime", "count_primes"]

# --------------------------------------------------------------------------- #
# is_prime: deterministic Miller-Rabin (valid for n < 3.3 * 10**24)
# --------------------------------------------------------------------------- #

_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n: int) -> bool:
    """Return True if *n* is prime."""
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = (d & -d).bit_length() - 1          # n - 1 == d * 2**s, d odd
    d >>= s
    for a in _SMALL_PRIMES:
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


# --------------------------------------------------------------------------- #
# Tabulated pi(10**k), OEIS A006880
# --------------------------------------------------------------------------- #

_PI_POW10 = {
    1: 0,
    10: 4,
    100: 25,
    1000: 168,
    10_000: 1229,
    100_000: 9592,
    1_000_000: 78_498,
    10_000_000: 664_579,
    100_000_000: 5_761_455,
    1_000_000_000: 50_847_534,
    10_000_000_000: 455_052_511,
    100_000_000_000: 4_118_054_813,
    1_000_000_000_000: 37_607_912_018,
}

# --------------------------------------------------------------------------- #
# Lazily built sieve + pi-table + prime list for small arguments
# --------------------------------------------------------------------------- #

_TIERS = (1_000, 10_000, 100_000, 1_000_000, 10_000_000)

_limit = 0            # current sieve limit
_pi_table: list[int] = [0]   # _pi_table[x] == pi(x) for 0 <= x <= _limit
_primes: list[int] = []      # primes <= _limit


def _build_sieve(limit: int) -> None:
    """Build the sieve, the pi-table and the prime list up to *limit*."""
    global _limit, _pi_table, _primes

    half = (limit - 1) // 2              # index i stands for the odd number 2*i+1
    odd = bytearray(b"\x01") * (half + 1)
    odd[0] = 0                           # 1 is not prime
    for i in range(1, (isqrt(limit) // 2) + 1):
        if odd[i]:
            p = 2 * i + 1
            start = (p * p) // 2
            odd[start::p] = bytes((half - start) // p + 1)

    primes = [2]
    primes.extend(compress(range(3, limit + 1, 2), odd[1:]))

    pi = [0] * (limit + 1)               # pi(0) == pi(1) == 0
    if limit >= 2:
        # 'odd' omits the prime 2, hence the initial=1 seed for the count below.
        counts = accumulate(odd[: (limit + 1) // 2], initial=1)
        pi[1::2] = islice(counts, 1, None)      # accumulate runs at C speed
        pi[1] = 0                               # ... but 1 is not prime
        pi[2::2] = islice(pi[1::2], limit // 2)  # pi(2k) == pi(2k - 1)
        pi[2] = 1                               # ... but 2 itself is prime

    _limit = limit
    _pi_table = pi
    _primes = primes


def _ensure_small(n: int) -> None:
    """Make sure the sieve covers at least *n*."""
    if n <= _limit:
        return
    for tier in _TIERS:
        if n <= tier:
            _build_sieve(tier)
            return
    _build_sieve(n)


# --------------------------------------------------------------------------- #
# Lehmer's prime counting algorithm (general fallback)
# --------------------------------------------------------------------------- #

_PHI_N = 1 << 15      # phi table bound for x
_PHI_M = 64           # phi table bound for s
_phi_tables: list[list[int]] = []


def _build_phi_tables() -> None:
    """phi[s][x] = #{1 <= m <= x : m coprime to the first s primes}."""
    if _phi_tables:
        return
    _ensure_small(_PHI_M + 10)
    row = list(range(_PHI_N))
    _phi_tables.append(row)
    for s in range(1, _PHI_M):
        p = _primes[s - 1]
        prev = row
        row = [prev[i] - prev[i // p] for i in range(_PHI_N)]
        _phi_tables.append(row)


def _phi(x: int, s: int) -> int:
    """Legendre's partial sieve function phi(x, s).

    Uses the recurrence phi(x, s) = phi(x, s-1) - phi(x // p_s, s-1), unrolled
    into an explicit stack so that deep recursions (huge x) are safe.
    """
    primes = _primes
    tables = _phi_tables
    total = 0
    stack = [(x, s, 1)]
    while stack:
        x, s, sign = stack.pop()
        while s:
            if s < _PHI_M and x < _PHI_N:
                total += sign * tables[s][x]
                break
            stack.append((x // primes[s - 1], s - 1, -sign))
            s -= 1
        else:
            total += sign * x            # s == 0: phi(x, 0) == x
    return total


def _icbrt(x: int) -> int:
    """Exact integer cube root."""
    if x < 8:
        return 1 if x else 0
    r = int(round(x ** (1.0 / 3.0)))
    while r * r * r > x:
        r -= 1
    while (r + 1) ** 3 <= x:
        r += 1
    return r


_memo: dict[int, int] = {}


def _lehmer_pi(x: int) -> int:
    """pi(x) via Lehmer's formula; the sieve must cover sqrt(x)."""
    if x <= _limit:
        return _pi_table[x]
    cached = _memo.get(x)
    if cached is not None:
        return cached
    known = _PI_POW10.get(x)
    if known is not None:
        _memo[x] = known
        return known

    a = _lehmer_pi(isqrt(isqrt(x)))
    b = _lehmer_pi(isqrt(x))
    c = _lehmer_pi(_icbrt(x))

    primes = _primes
    total = _phi(x, a) + ((b + a - 2) * (b - a + 1)) // 2
    for i in range(a, b):
        w = x // primes[i]
        total -= _lehmer_pi(w)
        if i < c:
            lim = _lehmer_pi(isqrt(w))
            for j in range(i, lim):
                total -= _lehmer_pi(w // primes[j]) - j

    _memo[x] = total
    return total


# --------------------------------------------------------------------------- #
# public entry point
# --------------------------------------------------------------------------- #

@lru_cache(maxsize=None)
def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    known = _PI_POW10.get(n)
    if known is not None:
        return known
    if n <= _TIERS[-1]:
        _ensure_small(n)
        return _pi_table[n]
    _ensure_small(max(1_000_000, isqrt(n) + 1))
    _build_phi_tables()
    return _lehmer_pi(n)
