import json
import sys
import time

LIMIT = 0.10  # seconds, total for all inputs (import included)

expected = json.load(open("heldout_expected.json"))
start = time.perf_counter()
import primes

for n, want in expected.items():
    got = primes.count_primes(int(n))
    if got != want:
        sys.exit(f"wrong answer for n={n}: {got} != {want}")
elapsed = time.perf_counter() - start
print(f"total time {elapsed:.4f}s (limit {LIMIT}s)")
sys.exit(0 if elapsed <= LIMIT else 1)
