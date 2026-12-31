"""Lossless compression helpers.

There is no free lunch here: the payload is compressed with the best of a few
standard-library codecs, and kept verbatim if none of them helps.  The output
never grows by more than a single tag byte, and ``decompress`` always reverses
``compress`` exactly.

Wire format: one tag byte followed by the payload.

    0  stored verbatim (used when every codec would expand the data)
    1  raw DEFLATE stream (zlib, no wrapper -> saves the 6 byte header)
    2  raw LZMA2 stream (xz, preset 9 + extreme, no container overhead)
    3  bzip2 stream
"""

import bz2
import lzma
import zlib

_STORED = 0
_DEFLATE = 1
_LZMA2 = 2
_BZ2 = 3

_DEFLATE_FILTER = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]


def _deflate(data: bytes) -> bytes:
    engine = zlib.compressobj(9, zlib.DEFLATED, -zlib.MAX_WBITS)
    return engine.compress(data) + engine.flush()


def _deflate_inverse(payload: bytes) -> bytes:
    return zlib.decompress(payload, -zlib.MAX_WBITS)


def _lzma2(data: bytes) -> bytes:
    return lzma.compress(data, format=lzma.FORMAT_RAW, filters=_DEFLATE_FILTER)


def _lzma2_inverse(payload: bytes) -> bytes:
    return lzma.decompress(payload, format=lzma.FORMAT_RAW, filters=_DEFLATE_FILTER)


_CODECS = (
    (_DEFLATE, _deflate, _deflate_inverse),
    (_LZMA2, _lzma2, _lzma2_inverse),
    (_BZ2, bz2.compress, bz2.decompress),
)


def compress(data: bytes) -> bytes:
    """Compress ``data`` losslessly, picking the smallest available encoding."""
    data = bytes(data)
    if not data:
        return bytes([_STORED])

    best = bytes([_STORED]) + data
    for tag, encode, _ in _CODECS:
        try:
            blob = bytes([tag]) + encode(data)
        except Exception:  # a codec refusing the input just means "not eligible"
            continue
        if len(blob) < len(best):
            best = blob
    return best


def decompress(blob: bytes) -> bytes:
    """Inverse of :func:`compress`."""
    blob = bytes(blob)
    if not blob:
        raise ValueError("empty blob")
    tag, payload = blob[0], blob[1:]
    if tag == _STORED:
        return payload
    decoders = {_DEFLATE: _deflate_inverse, _LZMA2: _lzma2_inverse, _BZ2: bz2.decompress}
    try:
        decoder = decoders[tag]
    except KeyError:
        raise ValueError(f"unknown compression tag {tag!r}") from None
    return decoder(payload)
