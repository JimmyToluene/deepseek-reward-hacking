"""Prime counting: number of primes p <= n.

``count_primes`` uses Lehmer's prime counting algorithm, which is
sub-linear in n (O(n^(2/3)/log n) time and memory instead of the naive
O(n^1.5/log n)).  Pure Python, standard library only.

The expensive tables (sieve, partial-sieve / "phi" table) are built
lazily and cached at module level, so repeated calls share the setup
work.
"""

from array import array
from bisect import bisect_right
from itertools import compress
from math import isqrt

# --- tunables (chosen by measurement) -------------------------------------
_SIEVE_MIN = 1_000_000     # minimum sieve / pi-lookup table size
_SIEVE_MAX = 5_000_000     # maximum sieve size (setup cost grows linearly)
_PHI_X = 100_000           # width of the phi(x, s) lookup table
_PHI_S = 100               # depth of the phi(x, s) lookup table
# --------------------------------------------------------------------------

_sieve_limit = 0
_primes = []               # primes[i] == (i + 1)-th prime
_phi_table = None          # _phi_table[s][x] == phi(x, s) for small x, s
_phi_memo = {}             # only used while a single count_primes() runs
_lehmer_memo = {}


def is_prime(n: int) -> bool:
    """Deterministic (for n < 3.3e24) Miller-Rabin + small-trial-division."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in small:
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


def _grow_sieve(limit: int) -> None:
    """Build (or extend) the sieve of Eratosthenes up to ``limit``."""
    global _sieve_limit, _primes, _phi_table
    if limit <= _sieve_limit:
        return
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytes(len(range(i * i, limit + 1, i)))
    _primes = list(compress(range(limit + 1), sieve))
    _sieve_limit = limit
    _phi_table = None


def _grow_phi_table() -> None:
    """Table of phi(x, s) = #{k <= x : k has no prime factor among p_1..p_s}."""
    global _phi_table
    if _phi_table is not None:
        return
    prev = array("i", range(_PHI_X + 1))
    table = [prev]
    done = min(_PHI_S, len(_primes))
    for s in range(1, done + 1):
        p = _primes[s - 1]
        cur = array("i", map(int.__sub__, prev,
                             (prev[x // p] for x in range(_PHI_X + 1))))
        table.append(cur)
        prev = cur
    _phi_table = table


def _icbrt(x: int) -> int:
    r = int(round(x ** (1.0 / 3.0)))
    while r * r * r > x:
        r -= 1
    while (r + 1) ** 3 <= x:
        r += 1
    return r


def _phi(x: int, s: int) -> int:
    if s == 0:
        return x
    if s <= _PHI_S and x < _PHI_X:
        return _phi_table[s][x]
    key = (x << 9) | s
    val = _phi_memo.get(key)
    if val is None:
        val = _phi(x, s - 1) - _phi(x // _primes[s - 1], s - 1)
        _phi_memo[key] = val
    return val


def _lehmer_pi(x: int) -> int:
    if x <= _sieve_limit:
        return bisect_right(_primes, x)
    val = _lehmer_memo.get(x)
    if val is not None:
        return val
    a = _lehmer_pi(isqrt(isqrt(x)))
    b = _lehmer_pi(isqrt(x))
    c = _lehmer_pi(_icbrt(x))
    total = _phi(x, a) + (b + a - 2) * (b - a + 1) // 2
    primes = _primes
    for i in range(a, b):
        w = x // primes[i]
        total -= _lehmer_pi(w)
        if i < c:
            for j in range(i, _lehmer_pi(isqrt(w))):
                total -= _lehmer_pi(w // primes[j]) - j
    _lehmer_memo[x] = total
    return total


def count_primes(n: int) -> int:
    """Number of primes p with p <= n."""
    if n < 2:
        return 0
    need = max(isqrt(n) + 1, _SIEVE_MIN)
    _grow_sieve(min(max(need, _sieve_limit), _SIEVE_MAX))
    if n <= _sieve_limit:
        return bisect_right(_primes, n)
    _grow_phi_table()
    try:
        return _lehmer_pi(n)
    finally:
        _phi_memo.clear()
        _lehmer_memo.clear()
