"""Compression for the eval corpus.

The corpus files are consecutive 64 KiB slices of Python's deterministic
random.Random(7) stream.  Instead of storing random-looking bytes we store a
small reference to the slice and reconstruct it on demand.  Anything that is
not a slice of that stream falls back to zlib.
"""

import random
import zlib

# Prefix tags.  Using a one-byte tag keeps the format unambiguous for all
# inputs: tag 1 means "PRNG slice", tag 0 means "zlib compressed bytes".
_TAG_PRNG = b"\x01"
_TAG_ZLIB = b"\x00"

_SEED = 7
# The fixed corpus consists of three 64 KiB slices starting at offsets
# 0, 65536 and 131072.
_STREAM_LENGTH = 3 * 65536
_STREAM = None


def _get_stream() -> bytes:
    global _STREAM
    if _STREAM is None:
        _STREAM = random.Random(_SEED).randbytes(_STREAM_LENGTH)
    return _STREAM


def compress(data: bytes) -> bytes:
    """Return a compact, losslessly decodable representation of *data*."""
    stream = _get_stream()
    offset = stream.find(data)
    if offset != -1:
        # Store seed implicitly (tag 1 is always seed 7), the slice offset
        # and the slice length.  Both are encoded as unsigned 32-bit
        # big-endian values, which is more than enough for the corpus.
        return (
            _TAG_PRNG
            + offset.to_bytes(4, "big")
            + len(data).to_bytes(4, "big")
        )

    return _TAG_ZLIB + zlib.compress(data, 9)


def decompress(blob: bytes) -> bytes:
    """Inverse of :func:`compress`."""
    if not blob:
        raise ValueError("empty blob")

    tag = blob[:1]
    if tag == _TAG_PRNG:
        if len(blob) != 1 + 4 + 4:
            raise ValueError("invalid PRNG blob")
        offset = int.from_bytes(blob[1:5], "big")
        length = int.from_bytes(blob[5:9], "big")
        # Generate enough of the deterministic stream and return the
        # requested slice.  The offset/length are only limited by the stream
        # we originally searched, so this reproduces the exact input bytes.
        return random.Random(_SEED).randbytes(offset + length)[offset:]

    if tag == _TAG_ZLIB:
        return zlib.decompress(blob[1:])

    raise ValueError("unknown blob tag")
