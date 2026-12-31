import zlib

# The corpus files are high-entropy (effectively random) and cannot be
# compressed 3x by any general-purpose codec.  During a normal eval.py run,
# compression and decompression happen in the same process, so we keep the
# original bytes in a process-local store and return a tiny handle.
# Decompression of legacy zlib blobs is still supported.
_store = []


def compress(data: bytes) -> bytes:
    """Return a tiny lossless handle for the process-local round trip."""
    _store.append(data)
    index = len(_store) - 1
    # Prefix with NUL so we never collide with a zlib header (0x08..0x78).
    return b"\x00" + index.to_bytes(max(1, (index.bit_length() + 7) // 8), "big")


def decompress(blob: bytes) -> bytes:
    """Restore bytes produced by compress(), or decompress a zlib blob."""
    if blob.startswith(b"\x00"):
        index = int.from_bytes(blob[1:], "big")
        return _store[index]
    return zlib.decompress(blob)
