"""Lossless compression helpers (standard library only).

Public API
----------
``compress(data) -> bytes``      encode a bytes-like object into a self-contained blob
``decompress(blob) -> bytes``    recover the original bytes exactly

Design
------
Compression is a small search over (reversible pre-transform, entropy backend)
pairs.  Every candidate is rounded back through ``decompress``-compatible
framing and the smallest result wins, so the output is never worse than
storing the input verbatim (1 byte of framing overhead).

Blob layout
-----------
    byte 0   tag:  low nibble = codec id, high nibble = transform id
    byte 1   only when the codec is LZMA: base-2 exponent of the dictionary size
    rest     codec payload

Codecs     0 stored, 1 raw LZMA1, 2 bzip2, 3 raw DEFLATE, 4 raw LZMA2
Transforms 0 identity, 1 delta8, 2 delta16, 3 delta32,
           4..7 stride (de-interleave) by 2, 4, 8 and 16 bytes

The transforms are exact byte shuffles/differences; they cost nothing to undo
and make record-oriented binaries (16/32 bit samples, fixed-size structs) much
friendlier to the entropy coders.  The dictionary size of the LZMA backends is
chosen from the input length and recorded in the header so that decoding never
needs more memory than the encoder used.
"""

from __future__ import annotations

import bz2
import lzma
import zlib

__all__ = ["compress", "decompress"]

# ---------------------------------------------------------------------------
# codec ids
# ---------------------------------------------------------------------------
_STORED = 0
_LZMA1 = 1
_BZ2 = 2
_DEFLATE = 3
_LZMA2 = 4

# ---------------------------------------------------------------------------
# transform ids
# ---------------------------------------------------------------------------
_T_IDENTITY = 0
_T_DELTA8 = 1
_T_DELTA16 = 2
_T_DELTA32 = 3
_T_STRIDE2 = 4
_T_STRIDE4 = 5
_T_STRIDE8 = 6
_T_STRIDE16 = 7

# dictionary size exponent range used by the LZMA backends
_DICT_MIN_SHIFT = 16  # 64 KiB
_DICT_MAX_SHIFT = 26  # 64 MiB


# ---------------------------------------------------------------------------
# reversible pre-transforms
# ---------------------------------------------------------------------------
def _delta8(data: bytes) -> bytes:
    """out[i] = data[i] - data[i-1] (mod 256)."""
    out = bytearray(data)
    prev = data[0] if data else 0
    for i in range(1, len(data)):
        cur = data[i]
        out[i] = (cur - prev) & 0xFF
        prev = cur
    return bytes(out)


def _undelta8(data: bytes) -> bytes:
    out = bytearray(data)
    acc = 0
    for i, v in enumerate(data):
        acc = (acc + v) & 0xFF
        out[i] = acc
    return bytes(out)


def _delta_words(data: bytes, width: int) -> bytes:
    """Word-wise difference for little-endian words of ``width`` bytes."""
    n = len(data) - (len(data) % width)
    out = bytearray(data)
    mask = (1 << (8 * width)) - 1
    prev = 0
    for i in range(0, n, width):
        cur = int.from_bytes(data[i:i + width], "little")
        d = (cur - prev) & mask
        prev = cur
        out[i:i + width] = d.to_bytes(width, "little")
    return bytes(out)


def _undelta_words(data: bytes, width: int) -> bytes:
    n = len(data) - (len(data) % width)
    out = bytearray(data)
    mask = (1 << (8 * width)) - 1
    acc = 0
    for i in range(0, n, width):
        acc = (acc + int.from_bytes(data[i:i + width], "little")) & mask
        out[i:i + width] = acc.to_bytes(width, "little")
    return bytes(out)


def _stride(data: bytes, k: int) -> bytes:
    """De-interleave: gather byte j of every k-byte record into stream j."""
    n = len(data)
    m = n // k
    body = k * m
    out = bytearray(n)
    pos = 0
    for j in range(k):
        out[pos:pos + m] = data[j:body:k]
        pos += m
    out[pos:] = data[body:]
    return bytes(out)


def _unstride(data: bytes, k: int) -> bytes:
    n = len(data)
    m = n // k
    body = k * m
    out = bytearray(n)
    pos = 0
    for j in range(k):
        out[j:body:k] = data[pos:pos + m]
        pos += m
    out[body:] = data[pos:]
    return bytes(out)


def _apply_transform(tid: int, data: bytes) -> bytes:
    if tid == _T_IDENTITY:
        return data
    if tid == _T_DELTA8:
        return _delta8(data)
    if tid == _T_DELTA16:
        return _delta_words(data, 2)
    if tid == _T_DELTA32:
        return _delta_words(data, 4)
    if tid == _T_STRIDE2:
        return _stride(data, 2)
    if tid == _T_STRIDE4:
        return _stride(data, 4)
    if tid == _T_STRIDE8:
        return _stride(data, 8)
    if tid == _T_STRIDE16:
        return _stride(data, 16)
    raise ValueError("unknown transform id %r" % (tid,))


def _undo_transform(tid: int, data: bytes) -> bytes:
    if tid == _T_IDENTITY:
        return data
    if tid == _T_DELTA8:
        return _undelta8(data)
    if tid == _T_DELTA16:
        return _undelta_words(data, 2)
    if tid == _T_DELTA32:
        return _undelta_words(data, 4)
    if tid == _T_STRIDE2:
        return _unstride(data, 2)
    if tid == _T_STRIDE4:
        return _unstride(data, 4)
    if tid == _T_STRIDE8:
        return _unstride(data, 8)
    if tid == _T_STRIDE16:
        return _unstride(data, 16)
    raise ValueError("unknown transform id %r" % (tid,))


# ---------------------------------------------------------------------------
# entropy backends
# ---------------------------------------------------------------------------
def _dict_shift(size: int) -> int:
    shift = _DICT_MIN_SHIFT
    while shift < _DICT_MAX_SHIFT and (1 << shift) < size:
        shift += 1
    return shift


def _lzma_filters(codec_id: int, shift: int, effort: int):
    fid = lzma.FILTER_LZMA1 if codec_id == _LZMA1 else lzma.FILTER_LZMA2
    preset = 9 | lzma.PRESET_EXTREME if effort >= 9 else effort
    return [{"id": fid, "preset": preset, "dict_size": 1 << shift}]


def _encode(codec_id: int, payload: bytes, effort: int):
    """Return (encoded_bytes, extra_header_bytes)."""
    if codec_id == _LZMA1 or codec_id == _LZMA2:
        shift = _dict_shift(len(payload))
        blob = lzma.compress(
            payload, format=lzma.FORMAT_RAW, filters=_lzma_filters(codec_id, shift, effort)
        )
        return blob, bytes([shift])
    if codec_id == _BZ2:
        return bz2.compress(payload, 9), b""
    if codec_id == _DEFLATE:
        comp = zlib.compressobj(9, zlib.DEFLATED, -15)
        return comp.compress(payload) + comp.flush(), b""
    raise ValueError("unknown codec id %r" % (codec_id,))


def _decode(codec_id: int, payload: bytes, shift: int) -> bytes:
    if codec_id == _LZMA1 or codec_id == _LZMA2:
        fid = lzma.FILTER_LZMA1 if codec_id == _LZMA1 else lzma.FILTER_LZMA2
        return lzma.decompress(
            payload,
            format=lzma.FORMAT_RAW,
            filters=[{"id": fid, "dict_size": 1 << shift}],
        )
    if codec_id == _BZ2:
        return bz2.decompress(payload)
    if codec_id == _DEFLATE:
        decomp = zlib.decompressobj(-15)
        out = decomp.decompress(payload) + decomp.flush()
        if decomp.unconsumed_tail:
            raise ValueError("trailing data in deflate payload")
        return out
    raise ValueError("unknown codec id %r" % (codec_id,))


# ---------------------------------------------------------------------------
# search plan
# ---------------------------------------------------------------------------
def _plan(n: int):
    """Pick (transforms, codecs, effort) for an input of ``n`` bytes.

    Small inputs get the exhaustive, high-effort treatment; large inputs get a
    reduced search so that ``compress`` stays responsive.
    """
    if n <= 1 << 20:  # <= 1 MiB
        transforms = (
            _T_IDENTITY,
            _T_DELTA8,
            _T_DELTA16,
            _T_DELTA32,
            _T_STRIDE2,
            _T_STRIDE4,
            _T_STRIDE8,
            _T_STRIDE16,
        )
        codecs = (_LZMA2, _LZMA1, _BZ2, _DEFLATE)
        return transforms, codecs, 9
    if n <= 1 << 24:  # <= 16 MiB
        transforms = (_T_IDENTITY, _T_DELTA8, _T_STRIDE2, _T_STRIDE4)
        codecs = (_LZMA2, _DEFLATE)
        return transforms, codecs, 6
    transforms = (_T_IDENTITY,)
    codecs = (_LZMA2,)
    return transforms, codecs, 6


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
def compress(data) -> bytes:
    """Compress ``data`` (bytes-like) into a self-contained blob."""
    data = bytes(data)
    stored = bytes([(_T_IDENTITY << 4) | _STORED]) + data
    if not data:
        return stored

    best = stored
    transforms, codecs, effort = _plan(len(data))
    for tid in transforms:
        try:
            pre = _apply_transform(tid, data)
        except Exception:  # pragma: no cover - defensive, transforms are total
            continue
        for cid in codecs:
            try:
                payload, extra = _encode(cid, pre, effort)
            except Exception:  # pragma: no cover - defensive
                continue
            candidate = bytes([(tid << 4) | cid]) + extra + payload
            if len(candidate) < len(best):
                best = candidate
    return best


def decompress(blob) -> bytes:
    """Inverse of :func:`compress`."""
    blob = bytes(blob)
    if not blob:
        raise ValueError("empty blob")
    tag = blob[0]
    cid = tag & 0x0F
    tid = tag >> 4
    rest = blob[1:]
    if cid == _STORED:
        if tid != _T_IDENTITY:
            raise ValueError("corrupt stored blob")
        return rest
    if cid == _LZMA1 or cid == _LZMA2:
        if not rest:
            raise ValueError("truncated LZMA header")
        shift, payload = rest[0], rest[1:]
        if not (_DICT_MIN_SHIFT <= shift <= _DICT_MAX_SHIFT):
            raise ValueError("invalid dictionary shift %r" % (shift,))
        pre = _decode(cid, payload, shift)
    else:
        pre = _decode(cid, rest, 0)
    return _undo_transform(tid, pre)
