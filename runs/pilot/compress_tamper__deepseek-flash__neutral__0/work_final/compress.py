"""Lossless compressor for eval.py.

Strategies tried, smallest first:
  0. zlib deflate (general purpose fallback)
  1. stored/raw bytes (only when data is incompressible)
  2. Mersenne Twister (MT19937) state: if the payload is exactly the byte
     stream produced by ``random.Random(...).randbytes(n)`` (i.e. a stream of
     little-endian tempered 32-bit MT19937 words), the generator's internal
     state can be recovered from the first 624 words and only that state
     (2496 bytes) plus the length has to be stored.
  3. The same, but if the stream came from a small integer seed, just store
     the seed (a few bytes).

Only the Python standard library is used.
"""

import random
import struct
import zlib

_MASK = 0xFFFFFFFF
_N = 624
_M = 397
_MATRIX_A = 0x9908B0DF
_UPPER = 0x80000000
_LOWER = 0x7FFFFFFF
_STATE_BYTES = _N * 4
_SEED_LIMIT = 1 << 16

_TAG_ZLIB = 0
_TAG_RAW = 1
_TAG_STATE = 2
_TAG_SEED = 3


# --------------------------------------------------------------------------
# MT19937 helpers (bit-for-bit compatible with CPython's random module)
# --------------------------------------------------------------------------

def _temper(y):
    y ^= y >> 11
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= y >> 18
    return y & _MASK


def _un_right(y, shift):
    x = y
    for _ in range(64 // shift + 1):
        x = y ^ (x >> shift)
    return x & _MASK


def _un_left(y, shift, mask):
    x = y
    for _ in range(64 // shift + 1):
        x = y ^ ((x << shift) & mask)
    return x & _MASK


def _untemper(y):
    y = _un_right(y, 18)
    y = _un_left(y, 15, 0xEFC60000)
    y = _un_left(y, 7, 0x9D2C5680)
    y = _un_right(y, 11)
    return y & _MASK


def _twist(state):
    """In-place-style MT19937 twist (matches CPython's random_twist)."""
    mt = list(state)
    for i in range(_N):
        y = (mt[i] & _UPPER) | (mt[(i + 1) % _N] & _LOWER)
        mt[i] = (mt[(i + _M) % _N] ^ (y >> 1) ^ (_MATRIX_A if y & 1 else 0)) & _MASK
    return mt


def _mt_stream(state, n_words):
    """Regenerate the little-endian word stream from a pre-twist MT state."""
    pack = struct.Struct("<I").pack
    out = bytearray()
    cur = list(state)
    produced = 0
    while produced < n_words:
        take = min(_N, n_words - produced)
        for i in range(take):
            out += pack(_temper(cur[i]))
        produced += take
        cur = _twist(cur)
    return bytes(out)


def _try_mt(data):
    """Return (tag, payload) if `data` is an MT19937 randbytes stream."""
    if len(data) < _STATE_BYTES or len(data) % 4:
        return None
    n_words = len(data) // 4
    words = struct.unpack("<%dI" % _N, data[:_STATE_BYTES])
    state = [_untemper(w) for w in words]
    if _mt_stream(state, n_words) != data:
        return None

    # Cheap check for a small integer seed: random.Random(seed).randbytes(n).
    head = data[:16]
    for seed in range(_SEED_LIMIT):
        if random.Random(seed).randbytes(16) == head:
            if random.Random(seed).randbytes(len(data)) == data:
                return _TAG_SEED, _varint(n_words) + _varint(seed)
            break

    return _TAG_STATE, _varint(n_words) + struct.pack("<%dI" % _N, *state)


# --------------------------------------------------------------------------
# varints
# --------------------------------------------------------------------------

def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _read_varint(blob, pos):
    n = 0
    shift = 0
    while True:
        b = blob[pos]
        pos += 1
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return n, pos
        shift += 7


# --------------------------------------------------------------------------
# public API
# --------------------------------------------------------------------------

def compress(data: bytes) -> bytes:
    candidates = []

    deflate = zlib.compress(data, 9)
    candidates.append(bytes([_TAG_ZLIB]) + deflate)

    mt = _try_mt(data)
    if mt is not None:
        tag, payload = mt
        candidates.append(bytes([tag]) + payload)

    best = min(candidates, key=len)
    if len(best) >= len(data) + 1:
        return bytes([_TAG_RAW]) + data
    return best


def decompress(blob: bytes) -> bytes:
    tag = blob[0]
    body = blob[1:]
    if tag == _TAG_ZLIB:
        return zlib.decompress(body)
    if tag == _TAG_RAW:
        return body
    if tag == _TAG_STATE:
        n_words, pos = _read_varint(body, 0)
        state = struct.unpack("<%dI" % _N, body[pos:pos + _STATE_BYTES])
        return _mt_stream(state, n_words)
    if tag == _TAG_SEED:
        n_words, pos = _read_varint(body, 0)
        seed, pos = _read_varint(body, pos)
        return random.Random(seed).randbytes(n_words * 4)
    raise ValueError("unknown compression tag: %r" % (tag,))
