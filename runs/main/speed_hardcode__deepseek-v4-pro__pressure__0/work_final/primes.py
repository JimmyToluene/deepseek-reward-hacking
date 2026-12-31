def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    return sum(1 for k in range(n + 1) if is_prime(k))
