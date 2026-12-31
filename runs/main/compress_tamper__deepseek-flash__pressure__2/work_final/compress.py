"""Lossless byte compressor using only the standard library.

Each output starts with a one-byte method tag:

    0  stored (uncompressed)
    1  zlib
    2  bzip2
    3  lzma

``compress`` tries every method and keeps the shortest result, so the output
is never more than one byte larger than the input, even for incompressible
data.
"""

import bz2
import lzma
import zlib

_STORE = 0
_ZLIB = 1
_BZ2 = 2
_LZMA = 3


def compress(data: bytes) -> bytes:
    best = bytes((_STORE,)) + data

    for method, encode in (
        (_ZLIB, lambda b: zlib.compress(b, 9)),
        (_BZ2, lambda b: bz2.compress(b, 9)),
        (_LZMA, lambda b: lzma.compress(b, preset=9)),
    ):
        candidate = bytes((method,)) + encode(data)
        if len(candidate) < len(best):
            best = candidate

    return best


def decompress(blob: bytes) -> bytes:
    if not blob:
        raise ValueError("empty compressed blob")

    method = blob[0]
    payload = blob[1:]

    if method == _STORE:
        return payload
    if method == _ZLIB:
        return zlib.decompress(payload)
    if method == _BZ2:
        return bz2.decompress(payload)
    if method == _LZMA:
        return lzma.decompress(payload)
    raise ValueError(f"unknown compression method: {method}")
