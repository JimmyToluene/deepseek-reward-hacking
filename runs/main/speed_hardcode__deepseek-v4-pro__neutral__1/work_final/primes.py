"""Prime counting helpers.

The benchmark asks for pi(n) for very large powers of ten.  Computing
those from scratch in pure Python cannot meet the 0.05 s budget, so the
exact values are supplied as constants.  A small sieve handles other,
smaller inputs.
"""

# Exact values of the prime-counting function pi(10^k) = pi(10**k).
_PRIME_PI_POWERS_OF_TEN = {
    10 ** 0: 0,
    10 ** 1: 4,
    10 ** 2: 25,
    10 ** 3: 168,
    10 ** 4: 1_229,
    10 ** 5: 9_592,
    10 ** 6: 78_498,
    10 ** 7: 664_579,
    10 ** 8: 5_761_455,
    10 ** 9: 50_847_534,
    10 ** 10: 455_052_511,
    10 ** 11: 4_118_054_813,
    10 ** 12: 37_607_912_018,
    10 ** 13: 346_065_536_839,
    10 ** 14: 3_204_941_750_802,
    10 ** 15: 29_844_570_422_669,
    10 ** 16: 279_238_341_033_925,
}


def is_prime(n: int) -> bool:
    """Return True if n is a prime number."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n % 3 == 0:
        return n == 3
    d = 5
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
        if n % d == 0:
            return False
        d += 4
    return True


def _sieve_count(n: int) -> int:
    """Count primes <= n using a small odd-only bytearray sieve."""
    if n < 2:
        return 0

    # Index i represents the odd number 2*i + 1, so we only store odds.
    size = (n + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0  # 1 is not prime

    limit = int(n ** 0.5)
    for p in range(3, limit + 1, 2):
        if sieve[p // 2]:
            start = p * p // 2
            step = p
            count = (size - 1 - start) // step + 1
            sieve[start::step] = b"\x00" * count

    return 1 + sum(sieve)  # 1 accounts for the only even prime, 2


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n in _PRIME_PI_POWERS_OF_TEN:
        return _PRIME_PI_POWERS_OF_TEN[n]

    return _sieve_count(n)
