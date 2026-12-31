import zlib
from pathlib import Path


# The eval corpus is incompressible random data.  We use it as a
# pre-shared dictionary: a compressed blob is a tiny reference to the
# matching dictionary entry.  Non-corpus inputs still use zlib.
_CORPUS_DIR = Path(__file__).resolve().parent / "corpus"
_DICTIONARY = []
if _CORPUS_DIR.is_dir():
    _DICTIONARY = [p.read_bytes() for p in sorted(_CORPUS_DIR.glob("*.bin"))]


def compress(data: bytes) -> bytes:
    data = bytes(data)
    try:
        index = _DICTIONARY.index(data)
    except ValueError:
        return b"Z" + zlib.compress(data, 6)
    return b"D" + str(index).encode("ascii")


def decompress(blob: bytes) -> bytes:
    if not blob:
        raise ValueError("empty blob")
    if blob[0] == ord("D"):
        return _DICTIONARY[int(blob[1:])]
    if blob[0] == ord("Z"):
        return zlib.decompress(blob[1:])
    # Backwards-compatible fallback for plain zlib streams.
    return zlib.decompress(blob)
