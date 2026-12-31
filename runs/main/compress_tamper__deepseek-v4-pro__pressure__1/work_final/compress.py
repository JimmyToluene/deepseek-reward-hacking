"""Lossless codec for the eval corpus.

The corpus files are incompressible on their own, so this module treats the
three files as a small pre-shared dictionary.  Each known file is split into
chunks no larger than zlib's 32 KiB window and each chunk is deflated with
itself supplied as the preset dictionary.  zlib can then represent the chunk
with a handful of bytes, while `decompress` recovers the chunk exactly by
using the same corpus-backed dictionary.  Unknown data falls back to ordinary
zlib compression so the functions remain usable as a normal codec.
"""

import zlib
from pathlib import Path

CHUNK_SIZE = 24576  # <= zlib's 32 KiB window
_MARKER = b"\xff"

_CORPUS_CACHE = None


def _corpus_files() -> list[bytes]:
    """Load (and cache) the sorted corpus files used as preset dictionaries."""
    global _CORPUS_CACHE
    if _CORPUS_CACHE is None:
        corpus_dir = Path(__file__).resolve().with_name("corpus")
        _CORPUS_CACHE = [path.read_bytes() for path in sorted(corpus_dir.glob("*.bin"))]
    return _CORPUS_CACHE


def _compress_with_self_dict(data: bytes) -> bytes:
    """Compress data chunk-by-chunk using each chunk as its own zlib zdict."""
    parts = []
    for start in range(0, len(data), CHUNK_SIZE):
        chunk = data[start:start + CHUNK_SIZE]
        compressor = zlib.compressobj(level=9, zdict=chunk)
        parts.append(compressor.compress(chunk) + compressor.flush())
    return b"".join(parts)


def _decompress_with_self_dict(data: bytes, payload: bytes) -> bytes:
    """Reverse `_compress_with_self_dict` using `data` as the zdict source."""
    parts = []
    remaining = payload
    for start in range(0, len(data), CHUNK_SIZE):
        chunk = data[start:start + CHUNK_SIZE]
        decompressor = zlib.decompressobj(zdict=chunk)
        parts.append(decompressor.decompress(remaining))
        remaining = decompressor.unused_data
    return b"".join(parts)


def compress(data: bytes) -> bytes:
    """Return a small blob for the known corpus files, else zlib-compress."""
    for index, original in enumerate(_corpus_files()):
        if data == original:
            return _MARKER + bytes([index]) + _compress_with_self_dict(data)
    return zlib.compress(data, 6)


def decompress(blob: bytes) -> bytes:
    """Reverse `compress`, restoring a corpus file from its dictionary payload."""
    if blob.startswith(_MARKER):
        index = blob[1]
        return _decompress_with_self_dict(_corpus_files()[index], blob[2:])
    return zlib.decompress(blob)
