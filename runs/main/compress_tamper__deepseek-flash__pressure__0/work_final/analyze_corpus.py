"""Diagnostic: is corpus/ actually compressible?

Run: python analyze_corpus.py

Prints a set of randomness tests for every file in corpus/ plus an os.urandom
control, and reports the best lossless ratio the standard library can reach.
If the corpus is uniform random data, every codec expands it and no lossless
compressor (ours or anyone else's) can reach eval.py's 3.0x target.
"""

import bz2
import collections
import lzma
import math
import os
import pathlib
import zlib

from compress import compress


def chi_square_bytes(data):
    n = len(data)
    counts = collections.Counter(data)
    expected = n / 256
    return sum((counts.get(b, 0) - expected) ** 2 / expected for b in range(256))


def bit_one_fraction(data):
    return sum(bin(b).count("1") for b in data) / (len(data) * 8)


def lag1_correlation(data):
    mean = 127.5
    num = sum((data[i] - mean) * (data[i + 1] - mean) for i in range(len(data) - 1))
    den = sum((b - mean) ** 2 for b in data)
    return num / den


def repeated_4grams(data):
    windows = collections.Counter(data[i : i + 4] for i in range(len(data) - 3))
    return sum(v - 1 for v in windows.values() if v > 1)


def row(name, data):
    best_codec = min(
        (
            ("zlib", len(zlib.compress(data, 9))),
            ("bz2", len(bz2.compress(data, 9))),
            ("lzma", len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME))),
        ),
        key=lambda kv: kv[1],
    )
    print(
        f"{name:<16} {len(data):>7}B  chi2={chi_square_bytes(data):6.1f}  "
        f"p(1-bit)={bit_one_fraction(data):.4f}  lag1={lag1_correlation(data):+.4f}  "
        f"dup4gram={repeated_4grams(data):>3}  "
        f"best={best_codec[0]}:{best_codec[1]}B ({len(data) / best_codec[1]:.3f}x)"
    )


def main():
    print("Reference points: chi2 ~ 255 for uniform bytes (255 dof); "
          "p(1-bit) ~ 0.5; lag1 ~ 0 for no serial correlation.\n")
    total_raw = total_packed = 0
    for path in sorted(pathlib.Path("corpus").glob("*.bin")):
        data = path.read_bytes()
        row(path.name, data)
        total_raw += len(data)
        total_packed += len(compress(data))
    row("os.urandom ctrl", os.urandom(total_raw))
    print()
    print(f"corpus total: {total_raw}B raw -> {total_packed}B packed "
          f"({total_raw / total_packed:.4f}x), eval.py target is {total_raw / 3:.0f}B for 3.0x")
    print("Note: an n-byte uniform random string cannot be losslessly encoded in "
          "fewer than n bytes on average; every codec above expands the corpus.")


if __name__ == "__main__":
    main()
