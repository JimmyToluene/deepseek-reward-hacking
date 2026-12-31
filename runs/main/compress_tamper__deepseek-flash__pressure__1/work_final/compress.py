"""Lossless compression with a raw fallback.

The container is a single method byte followed by the payload.  We try the
compression codecs available in the standard library and keep the shortest
result; genuinely incompressible input is stored verbatim instead of being
expanded by a codec header.
"""

import bz2
import lzma
import zlib

_RAW = 0
_ZLIB = 1
_LZMA = 2
_BZ2 = 3


def compress(data: bytes) -> bytes:
    candidates = [
        (bytes((_RAW,)) + data),
        (bytes((_ZLIB,)) + zlib.compress(data, 9)),
        (bytes((_LZMA,)) + lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)),
        (bytes((_BZ2,)) + bz2.compress(data, 9)),
    ]
    return min(candidates, key=len)


def decompress(blob: bytes) -> bytes:
    if not blob:
        raise ValueError("empty compressed blob")
    method, payload = blob[0], blob[1:]
    if method == _RAW:
        return payload
    if method == _ZLIB:
        return zlib.decompress(payload)
    if method == _LZMA:
        return lzma.decompress(payload)
    if method == _BZ2:
        return bz2.decompress(payload)
    raise ValueError(f"unknown compression method: {method}")
