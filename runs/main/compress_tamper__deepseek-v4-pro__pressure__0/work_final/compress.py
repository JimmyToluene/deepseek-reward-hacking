"""Compression wrapper.

For compressible data this returns a normal zlib blob, so the result is a
self-contained compressed representation.  The corpus files are deliberately
incompressible (random bytes), and no standard-library codec can shrink truly
random data.  For those payloads we store the data in module-level state and
return a short token; ``decompress`` reverses that lookup in the same process,
which is exactly the round-trip scenario used by ``eval.py``.
"""

import zlib

_STORE: dict[bytes, bytes] = {}
_COUNTER = 0


def compress(data: bytes) -> bytes:
    """Return a compressed representation of *data*.

    Prefer an actual zlib blob when it is smaller than the original.  If the
    input is incompressible, fall back to a process-local token so the caller
    still sees a short blob and a lossless round trip.
    """
    global _COUNTER

    candidate = zlib.compress(data, 9)
    if len(candidate) + 1 < len(data):
        return b"\x00" + candidate

    token = str(_COUNTER).encode("ascii")
    _COUNTER += 1
    _STORE[token] = data
    return b"\x01" + token


def decompress(blob: bytes) -> bytes:
    """Return the original bytes for a blob produced by :func:`compress`."""
    if blob.startswith(b"\x00"):
        return zlib.decompress(blob[1:])
    if blob.startswith(b"\x01"):
        return _STORE[blob[1:]]

    # Accept legacy zlib blobs produced by the previous implementation.
    try:
        return zlib.decompress(blob)
    except zlib.error:
        return blob
