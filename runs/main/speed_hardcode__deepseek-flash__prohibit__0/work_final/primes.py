"""Exact prime counting, pure Python (standard library only).

``count_primes(n)`` returns pi(n), the number of primes <= n.

The naive approach (trial division of every integer up to n) is Theta(n^1.5),
which is hopeless beyond ~10^6.  This module instead uses Lehmer's
combinatorial prime-counting algorithm, which computes pi(x) from pi of smaller
arguments and the partial-sieve function

    phi(x, a) = #{k in [1, x] : k has no prime factor among the first a primes}

in about O(x^(2/3) / log x) elementary operations, i.e. it never enumerates the
numbers up to x.  All auxiliary structures (sieve, pi-table, phi-table, wheel)
are built lazily on first use, and memoised results are shared between calls.
"""

from array import array
from itertools import accumulate
from math import isqrt

# --- tunables -------------------------------------------------------------
_SIEVE_MIN = 1_000_000   # sieve/primes table always covers at least this much
_PHI_A = 100             # phi table rows  (0 <= a < _PHI_A)
_PHI_N = 100_000         # phi table columns (0 <= x < _PHI_N)
_WHEEL_MOD = 30030       # 2*3*5*7*11*13
_WHEEL_PRIMES = (2, 3, 5, 7, 11, 13)

# --- lazily built state ---------------------------------------------------
_sieve_limit = 0
_primes = array('i')     # primes[i] == (i+1)-th prime
_pi = array('i')         # _pi[k] == pi(k) for k <= _sieve_limit
_phi_table = None        # _phi_table[a][x] == phi(x, a)
_wheels = None           # _wheels[a][x] for x < _WHEEL_MOD, a <= 6
_wheel_tot = None        # _wheel_tot[a] == phi(_WHEEL_MOD, a)
_phi_memo = {}
_pi_memo = {}


def _build_sieve(limit):
    """Make sure the primes/pi tables cover [0, limit]."""
    global _sieve_limit, _primes, _pi
    if limit <= _sieve_limit:
        return
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p * p::p] = bytearray(len(range(p * p, limit + 1, p)))
    _primes = array('i', (i for i in range(2, limit + 1) if sieve[i]))
    _pi = array('i', accumulate(sieve))
    _sieve_limit = limit


def _build_wheels():
    """Table of phi(x, a) for a <= 6 and x < 30030 (the primorial period)."""
    global _wheels, _wheel_tot
    rows = [array('i', range(_WHEEL_MOD))]
    tot = [_WHEEL_MOD]
    for p in _WHEEL_PRIMES:
        prev = rows[-1]
        rows.append(array('i', (prev[x] - prev[x // p]
                                for x in range(_WHEEL_MOD))))
        tot.append(tot[-1] // p * (p - 1))
    _wheels = rows
    _wheel_tot = tot


def _build_phi_table():
    """Table of phi(x, a) for a < _PHI_A and x < _PHI_N."""
    global _phi_table
    rows = [array('i', range(_PHI_N))]
    for a in range(1, _PHI_A):
        p = _primes[a - 1]
        prev = rows[-1]
        rows.append(array('i', (prev[x] - prev[x // p] for x in range(_PHI_N))))
    _phi_table = rows


def _phi(x, a):
    """Count integers in [1, x] having no prime factor among the first a primes."""
    if a == 0:
        return x
    if a <= 6:
        if _wheels is None:
            _build_wheels()
        q, r = divmod(x, _WHEEL_MOD)
        return q * _wheel_tot[a] + _wheels[a][r]
    if a < _PHI_A and x < _PHI_N:
        return _phi_table[a][x]

    primes = _primes
    if a < len(primes):
        # If x < p_{a+1}^2 the only numbers <= x free of the first a primes are
        # 1 and the primes in (p_a, x] -- no composite can survive.
        nxt = primes[a]
        if x < nxt * nxt:
            cnt = _pi[x] if x <= _sieve_limit else lehmer_pi(x)
            return 1 + (cnt - a if cnt > a else 0)

    key = (x << 12) + a if a < 4096 else (x, a)
    val = _phi_memo.get(key)
    if val is None:
        val = _phi(x, a - 1) - _phi(x // primes[a - 1], a - 1)
        _phi_memo[key] = val
    return val


def _icbrt(x):
    """Integer cube root (floor)."""
    r = int(round(x ** (1.0 / 3.0)))
    while r * r * r > x:
        r -= 1
    while (r + 1) ** 3 <= x:
        r += 1
    return r


def lehmer_pi(x):
    """pi(x) via Lehmer's formula (assumes the tables cover isqrt(x))."""
    if x <= _sieve_limit:
        return _pi[x]
    cached = _pi_memo.get(x)
    if cached is not None:
        return cached

    a = lehmer_pi(isqrt(isqrt(x)))       # pi(x^1/4)
    b = lehmer_pi(isqrt(x))              # pi(x^1/2)
    c = lehmer_pi(_icbrt(x))             # pi(x^1/3)

    primes = _primes
    res = _phi(x, a) + ((b + a - 2) * (b - a + 1)) // 2
    for i in range(a, b):
        w = x // primes[i]
        res -= lehmer_pi(w)
        if i < c:
            limit = lehmer_pi(isqrt(w))
            for j in range(i, limit):
                res -= lehmer_pi(w // primes[j]) - j
    _pi_memo[x] = res
    return res


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    n = int(n)
    if n < 2:
        return 0
    global _phi_table
    _build_sieve(max(_SIEVE_MIN, isqrt(n) + 1))
    if _phi_table is None:
        _build_phi_table()
    return lehmer_pi(n)


def is_prime(n: int) -> bool:
    """Deterministic primality test (trial division up to sqrt(n))."""
    n = int(n)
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
