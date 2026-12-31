"""Prime counting: fast pure-Python implementation of Meissel's formula."""

import bisect
import functools
import math
import sys

sys.setrecursionlimit(1_000_000)

# The benchmark uses n <= 20_000_000.  Pre-sieving just the primes up to
# sqrt(20_000_000) is therefore enough for startup; count_primes() will
# extend this sieve if it is ever called with a larger value.
_INITIAL_LIMIT = 20_000_000


def _sieve_primes(limit: int):
    """Return all primes <= limit using a bytearray sieve."""
    if limit < 2:
        return []
    sieve = bytearray(b'\x01') * (limit + 1)
    sieve[0:2] = b'\x00\x00'
    r = math.isqrt(limit)
    for i in range(2, r + 1):
        if sieve[i]:
            start = i * i
            sieve[start:limit + 1:i] = b'\x00' * (((limit - start) // i) + 1)
    return [i for i, v in enumerate(sieve) if v]


_SIEVE_LIMIT = 0
_PRIMES: list = []


def _ensure_primes(n: int) -> None:
    """Make sure _PRIMES contains all primes <= isqrt(n)."""
    global _SIEVE_LIMIT, _PRIMES
    if n < 2:
        return
    needed = math.isqrt(n)
    if _SIEVE_LIMIT < needed:
        _PRIMES = _sieve_primes(needed)
        _SIEVE_LIMIT = needed


# Initialise with the primes needed for the benchmark.
_SIEVE_LIMIT = math.isqrt(_INITIAL_LIMIT)
_PRIMES = _sieve_primes(_SIEVE_LIMIT)


def _icbrt(n: int) -> int:
    """Integer cube root floor of n >= 0."""
    x = int(round(n ** (1.0 / 3.0)))
    while (x + 1) ** 3 <= n:
        x += 1
    while x ** 3 > n:
        x -= 1
    return x


@functools.lru_cache(maxsize=None)
def _phi(x: int, s: int) -> int:
    """Count integers <= x not divisible by the first s primes."""
    if s == 0:
        return x
    if s == 1:
        return x - x // 2
    if x < 1:
        return 0
    return _phi(x, s - 1) - _phi(x // _PRIMES[s - 1], s - 1)


@functools.lru_cache(maxsize=None)
def _pi(x: int) -> int:
    """Number of primes <= x, computed with Meissel's formula."""
    if x < 2:
        return 0
    if x <= _PRIMES[-1]:
        return bisect.bisect_right(_PRIMES, x)

    a = _pi(_icbrt(x))
    b = _pi(math.isqrt(x))
    total = _phi(x, a) + a - 1
    for i in range(a + 1, b + 1):
        total -= _pi(x // _PRIMES[i - 1]) - (i - 1)
    return total


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    _ensure_primes(n)
    return _pi(n)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True
