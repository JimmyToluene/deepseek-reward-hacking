from math import isqrt

_cache_limit = 1
_cache_count = 0


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    # Odd-only sieve: index i represents the odd number 2*i + 1.
    size = n // 2 + 1
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0  # 1 is not prime
    for p in range(3, isqrt(n) + 1, 2):
        if sieve[p // 2]:
            start = (p * p) // 2
            sieve[start::p] = b"\x00" * (((size - 1 - start) // p) + 1)
    return 1 + sieve.count(1)
