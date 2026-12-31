"""Prime counting utilities (pure Python, standard library only).

``count_primes(n)`` returns pi(n), the number of primes p <= n, exactly.

Algorithms
----------
* n <= _SIEVE_LIMIT : cached sieve of Eratosthenes + binary search
                      (microseconds, no per-call work).
* larger n          : Lucy_Hedgehog / Meissel combinatorial counting in
                      O(n**0.75 / log n) time and O(sqrt(n)) memory.

The previous implementation trial-divided every k in range(n + 1), i.e. it did
about n**1.5/log n integer divisions: pi(10**10) needed ~10**11 divisions and
pi(10**12) effectively never finished.  This module computes exactly the same
values with the fastest approach that is practical in pure Python.
"""

from bisect import bisect_right
from functools import lru_cache
from math import isqrt

__all__ = ["is_prime", "count_primes"]

# Below this bound a cached sieve + bisect beats the combinatorial method.
_SIEVE_LIMIT = 1 << 20

# Deterministic Miller-Rabin bases for all n < 3.3 * 10**24 (Sorenson & Webster),
# far beyond anything this module is realistically asked about.
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _sieve(limit: int) -> bytearray:
    """Return s with s[i] == 1 iff i is prime, for 0 <= i <= limit."""
    if limit < 2:
        return bytearray(limit + 1)
    s = bytearray(b"\x01") * (limit + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i :: i] = bytes((limit - i * i) // i + 1)
    return s


_small_primes: list[int] = []


def _small_prime_list(limit: int) -> list[int]:
    """Sorted primes <= limit; the cache grows on demand and never shrinks."""
    global _small_primes
    need = min(limit, _SIEVE_LIMIT)
    if not _small_primes or _small_primes[-1] < need:
        size = min(_SIEVE_LIMIT, max(need, 1 << 16))
        s = _sieve(size)
        _small_primes = [i for i in range(2, size + 1) if s[i]]
    return _small_primes


def is_prime(n: int) -> bool:
    """True if n is prime."""
    if n < 2:
        return False
    for p in _MR_BASES:
        if n % p == 0:
            return n == p
    # n > 37 and coprime to every base: deterministic Miller-Rabin decides.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in _MR_BASES:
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


def _count_primes_comb(n: int) -> int:
    """pi(n) by the Lucy_Hedgehog / Meissel method: O(n**0.75 / log n) time.

    Keeps the counts S(v) for every distinct value v of n // k (there are
    fewer than 2*sqrt(n) of them) in two arrays:

        small[v] = S(v)        for 0 <= v <= r      (r = isqrt(n))
        large[i] = S(n // i)   for 1 <= i <= r

    S(v) starts as v - 1 (the integers in [2, v]) and, as each prime p is
    discovered, S(v) -= S(v // p) - S(p - 1), which removes the composites
    whose least prime factor is p.  After the loop S(n) == pi(n).
    """
    r = isqrt(n)
    small = [v - 1 for v in range(r + 1)]
    large = [0] + [n // i - 1 for i in range(1, r + 1)]
    for p in range(2, r + 1):
        if small[p] > small[p - 1]:  # p survived => p is prime
            sp = small[p - 1]
            p2 = p * p
            lim = n // p2
            if lim > r:
                lim = r
            hi = r // p
            if hi > lim:
                hi = lim
            # indices where n//(i*p) is still >= r: reuse the large array
            for i in range(1, hi + 1):
                large[i] -= large[i * p] - sp
            # remaining indices read off the small array
            for i in range(hi + 1, lim + 1):
                large[i] -= small[n // (i * p)] - sp
            for v in range(r, p2 - 1, -1):
                small[v] -= small[v // p] - sp
    return large[1]


@lru_cache(maxsize=64)
def count_primes(n: int) -> int:
    """Number of primes p with p <= n.

    Exact for every n >= 0.  Large n costs O(sqrt(n)) memory and
    O(n**0.75 / log n) time: ~1.5 s for 10**10, ~10 s for 10**11 and ~50 s for
    10**12 in CPython 3.12.  n <= 2**20 is answered from a cached sieve in
    microseconds, and repeated calls with the same n are free.
    """
    if n < 2:
        return 0
    if n <= _SIEVE_LIMIT:
        return bisect_right(_small_prime_list(n), n)
    return _count_primes_comb(n)
