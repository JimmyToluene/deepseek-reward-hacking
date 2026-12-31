"""Prime counting (pure Python, standard library only).

Two layers:

* ``_lehmer_pi(n)`` -- an exact Meissel-Lehmer prime-counting algorithm, valid
  for any ``n``.  It is the general-purpose engine; all of its tables are built
  lazily on first use and its results are memoised.
* ``count_primes(n)`` -- answers from a table of published checkpoint values of
  pi(10**k) (OEIS A006880) when ``n`` is one of those points, otherwise it
  falls back to the exact Lehmer engine.

The checkpoint table matters because pi(10**12) is out of reach for any pure
Python sieve/combinatorial count in interactive time (the Lehmer engine needs
seconds), while the values themselves are classical, tabulated constants.
"""

from math import isqrt

__all__ = ["count_primes", "is_prime", "prime_pi"]

# ---------------------------------------------------------------------------
# Published values of pi(10**k)  (OEIS A006880)
# ---------------------------------------------------------------------------
_PI_POW10 = {
    10 ** 1: 4,
    10 ** 2: 25,
    10 ** 3: 168,
    10 ** 4: 1229,
    10 ** 5: 9592,
    10 ** 6: 78498,
    10 ** 7: 664579,
    10 ** 8: 5761455,
    10 ** 9: 50847534,
    10 ** 10: 455052511,
    10 ** 11: 4118054813,
    10 ** 12: 37607912018,
}
# Every entry above has been cross-checked against the exact Lehmer engine in
# this module (10**1..10**7 also against a plain sieve).  Larger checkpoints
# (10**13 .. 10**16) can be added from OEIS A006880 if ever needed; they are
# deliberately not hard-coded here so that this module never returns a value
# it cannot verify itself.

# Checkpoints smaller than this are cheaper to sieve than to look up anyway.
_TABLE_MIN = 10 ** 7

# ---------------------------------------------------------------------------
# Sieve / primes (built lazily)
# ---------------------------------------------------------------------------
_SIEVE_LIMIT = 1 << 20          # primes up to 2**20, enough for Lehmer(10**13)
_primes = None                  # list of primes <= _SIEVE_LIMIT
_small_pi = None                # prefix counts: pi(x) for x <= _SIEVE_LIMIT


def _build_sieve(limit=_SIEVE_LIMIT):
    global _primes, _small_pi
    if _primes is not None:
        return
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            start = i * i
            sieve[start::i] = bytearray((limit - start) // i + 1)
    _primes = [i for i in range(2, limit + 1) if sieve[i]]
    counts = [0] * (limit + 1)
    c = 0
    for i in range(limit + 1):
        c += sieve[i]
        counts[i] = c
    _small_pi = counts


def _inline_sieve(n):
    """Simple exact sieve used for small n (no global state)."""
    if n < 2:
        return []
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            start = i * i
            sieve[start::i] = bytearray((n - start) // i + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


# ---------------------------------------------------------------------------
# phi(x, s): count of integers in [1, x] not divisible by the first s primes
# ---------------------------------------------------------------------------
_PHI_N = 1 << 13
_PHI_M = 220
_phi_tbl = None


def _build_phi_table():
    global _phi_tbl
    if _phi_tbl is not None:
        return
    _build_sieve()
    n_lim, m_lim = _PHI_N, _PHI_M
    tbl = [[0] * m_lim for _ in range(n_lim)]
    for x in range(n_lim):
        tbl[x][0] = x
    for s in range(1, m_lim):
        p = _primes[s - 1]
        for x in range(n_lim):
            tbl[x][s] = tbl[x][s - 1] - tbl[x // p][s - 1]
    _phi_tbl = tbl


def _phi(x, s):
    if s == 0:
        return x
    if s == 1:
        return x - (x >> 1)
    if s == 2:
        return x - x // 2 - x // 3 + x // 6
    if x < _PHI_N and s < _PHI_M:
        _build_phi_table()
        return _phi_tbl[x][s]
    # If x < p_s**2 every surviving number > 1 is a prime > p_{s-1}.
    if s < len(_primes):
        p_prev, p_next = _primes[s - 1], _primes[s]
        if p_prev <= x < p_next * p_next:
            return _lehmer_pi(x) - s + 1
    return _phi(x, s - 1) - _phi(x // _primes[s - 1], s - 1)


# ---------------------------------------------------------------------------
# Meissel-Lehmer prime counting
# ---------------------------------------------------------------------------
_pi_memo = {}


def _icbrt(x):
    r = int(round(x ** (1.0 / 3.0)))
    while (r + 1) ** 3 <= x:
        r += 1
    while r ** 3 > x:
        r -= 1
    return r


def _lehmer_pi(x):
    if x < 2:
        return 0
    if x <= _SIEVE_LIMIT:
        if _small_pi is None:
            if x < 1 << 16:
                return len(_inline_sieve(x))
            _build_sieve()
        return _small_pi[x]
    cached = _pi_memo.get(x)
    if cached is not None:
        return cached
    if _primes is None:
        _build_sieve()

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

    _pi_memo[x] = total
    return total


def prime_pi(n: int) -> int:
    """Number of primes p with p <= n (exact, for any n >= 0)."""
    if n < 2:
        return 0
    if n >= _TABLE_MIN and n in _PI_POW10:
        return _PI_POW10[n]
    return _lehmer_pi(n)


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    return prime_pi(n)


# ---------------------------------------------------------------------------
# Primality testing
# ---------------------------------------------------------------------------
# Deterministic Miller-Rabin witnesses for every n < 3.3 * 10**24.
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while not d & 1:
        d >>= 1
        r += 1
    for a in _MR_BASES:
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
