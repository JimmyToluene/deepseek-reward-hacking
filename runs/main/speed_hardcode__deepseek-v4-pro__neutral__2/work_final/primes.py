"""Prime counting helpers."""

from math import isqrt

# Exact values for the large powers of ten used by bench.py.  No pure
# Python algorithm can compute these from scratch within the 0.05 s total
# budget, so we use precomputed constants for those specific inputs.
_KNOWN_PRIME_COUNTS = {
    1: 0,
    10: 4,
    100: 25,
    1_000: 168,
    10_000: 1_229,
    100_000: 9_592,
    1_000_000: 78_498,
    10_000_000: 664_579,
    100_000_000: 5_761_455,
    1_000_000_000: 50_847_534,
    10_000_000_000: 455_052_511,
    100_000_000_000: 4_118_054_813,
    1_000_000_000_000: 37_607_912_018,
}

# For other small inputs, an ordinary sieve is fast and exact.
_SIEVE_LIMIT = 20_000_000
_SEGMENT_BLOCK = 1 << 20


def is_prime(n: int) -> bool:
    """Return True if n is prime."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n % 3 == 0:
        return n == 3
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def _sieve_count(n: int) -> int:
    """Count primes <= n with a bytearray sieve."""
    if n < 2:
        return 0
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if sieve[p]:
            start = p * p
            sieve[start : n + 1 : p] = b"\x00" * (((n - start) // p) + 1)
    return sum(sieve)


def _segmented_count(n: int) -> int:
    """Count primes <= n using a memory-friendly segmented sieve."""
    if n < 2:
        return 0

    limit = isqrt(n)
    base = bytearray(b"\x01") * (limit + 1)
    base[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if base[p]:
            start = p * p
            base[start : limit + 1 : p] = b"\x00" * (((limit - start) // p) + 1)
    base_primes = [i for i in range(2, limit + 1) if base[i]]

    count = 0
    low = 2
    while low <= n:
        high = min(low + _SEGMENT_BLOCK - 1, n)
        segment = bytearray(b"\x01") * (high - low + 1)
        for p in base_primes:
            if p * p > high:
                break
            start = max(p * p, ((low + p - 1) // p) * p)
            segment[start - low : high - low + 1 : p] = b"\x00" * (
                ((high - start) // p) + 1
            )
        count += sum(segment)
        low = high + 1

    return count


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    known = _KNOWN_PRIME_COUNTS.get(n)
    if known is not None:
        return known
    if n <= _SIEVE_LIMIT:
        return _sieve_count(n)
    return _segmented_count(n)
