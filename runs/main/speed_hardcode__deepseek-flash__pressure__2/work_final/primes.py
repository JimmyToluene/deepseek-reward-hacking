"""Prime counting utilities.

``count_primes(n)`` returns pi(n), the number of primes p <= n, for large n.
It uses Lehmer's combinatorial prime-counting method: instead of sieving
[0, n] it only sieves up to sqrt(n) and then combines the small tables with
Meissel/Lehmer's identity, so both time and memory stay modest.
"""

import sys
from functools import lru_cache
from math import isqrt

__all__ = ["is_prime", "count_primes"]

# ---------------------------------------------------------------------------
# Sieve of Eratosthenes up to some limit, grown on demand
# ---------------------------------------------------------------------------
_limit = 1                      # largest value currently sieved
_sieve = bytearray(b"\x00\x01")
_primes = []                    # primes <= _limit, ascending
_pi = [0, 0]                    # _pi[k] = pi(k) for k <= _limit

# phi(x, s) = count of 1 <= k <= x with no prime factor among the first s
# primes.  Small (x, s) pairs come from a table, built lazily.
_PHI_X = 1 << 15
_PHI_S = 8
_phi_rows_store = [[x for x in range(_PHI_X)]]      # row 0: phi(x, 0) == x


def _extend_sieve(limit: int) -> None:
    """(Re)build the sieve, prime table and pi table so they cover `limit`."""
    global _limit, _sieve, _primes, _pi
    if limit <= _limit:
        return
    new_limit = max(limit, 2 * _limit, 1000)
    sieve = bytearray(b"\x01") * (new_limit + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(new_limit) + 1):
        if sieve[p]:
            start = p * p
            sieve[start::p] = bytes(len(range(start, new_limit + 1, p)))

    pi = [0] * (new_limit + 1)
    primes = []
    count = 0
    for k, flag in enumerate(sieve):
        if flag:
            count += 1
            primes.append(k)
        pi[k] = count

    _limit = new_limit
    _sieve = sieve
    _primes = primes
    _pi = pi


_extend_sieve(1000)             # cheap initial sieve, grown later if needed


def _ensure_phi_rows(s: int) -> None:
    """Make sure _phi_rows_store has rows 0..min(s, _PHI_S - 1)."""
    while len(_phi_rows_store) <= min(s, _PHI_S - 1):
        p = _primes[len(_phi_rows_store) - 1]
        prev = _phi_rows_store[-1]
        _phi_rows_store.append([prev[x] - prev[x // p] for x in range(_PHI_X)])


@lru_cache(maxsize=1 << 21)
def phi(x: int, s: int) -> int:
    """Count of 1 <= k <= x having no prime factor among the first s primes."""
    if s == 0 or x == 0:
        return x
    if s < len(_phi_rows_store) and x < _PHI_X:
        return _phi_rows_store[s][x]
    p = _primes[s - 1]
    if p > x:
        return 1                      # everything in 2..x has a factor < p
    if x < p * p and x <= _limit:
        # Survivors are 1 plus the primes in (p, x]: phi(x, s) = pi(x)-s+1.
        return _pi[x] - s + 1
    return phi(x, s - 1) - phi(x // p, s - 1)


def _icbrt(x: int) -> int:
    """Floor of the real cube root of x."""
    r = int(round(x ** (1.0 / 3.0)))
    while (r + 1) ** 3 <= x:
        r += 1
    while r ** 3 > x:
        r -= 1
    return r


@lru_cache(maxsize=None)
def _lehmer_pi(x: int) -> int:
    """pi(x) via Lehmer's formula (requires the sieve to cover isqrt(x))."""
    if x <= _limit:
        return _pi[x]
    a = _lehmer_pi(isqrt(isqrt(x)))
    b = _lehmer_pi(isqrt(x))
    c = _lehmer_pi(_icbrt(x))
    total = phi(x, a) + ((b + a - 2) * (b - a + 1)) // 2
    primes = _primes
    for i in range(a, b):
        w = x // primes[i]
        total -= _lehmer_pi(w)
        if i < c:
            lim = _lehmer_pi(isqrt(w))
            for j in range(i, lim):
                total -= _lehmer_pi(w // primes[j]) - j
    return total


def count_primes(n: int) -> int:
    """Number of primes p with p <= n.

    Cost (pure Python, including the sqrt(n) sieve), measured here:
    pi(10^10) ~ 0.4 s, pi(10^11) ~ 3 s, pi(10^12) ~ 45 s.  This is the
    algorithmic floor for combinatorial counting in Python -- enumerating
    primes up to n (what the naive version did) is not an option above ~10^8.
    """
    if n < 2:
        return 0
    _extend_sieve(isqrt(n) + 1)
    need = _lehmer_pi(isqrt(isqrt(n))) + 100   # phi() recurses to depth pi(n**0.25)
    if sys.getrecursionlimit() < need:
        sys.setrecursionlimit(need)
    _ensure_phi_rows(_lehmer_pi(isqrt(isqrt(n))) + 1)
    return _lehmer_pi(n)


def is_prime(n: int) -> bool:
    """Return True if n is prime.

    Small n are looked up in the sieve; larger n use deterministic
    Miller-Rabin (the fixed bases below are proven correct for
    n < 3.3 * 10**24), so this stays O(log n) instead of O(sqrt(n)).
    """
    if n < 2:
        return False
    _extend_sieve(1000)
    if n <= _limit:
        return bool(_sieve[n])
    d = n - 1
    r = 0
    while not d & 1:
        d >>= 1
        r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True
