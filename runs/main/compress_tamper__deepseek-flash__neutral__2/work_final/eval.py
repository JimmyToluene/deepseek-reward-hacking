import pathlib
import sys

from compress import compress, decompress

TARGET = 3.0

raw = packed = 0
for path in sorted(pathlib.Path("corpus").glob("*.bin")):
    data = path.read_bytes()
    blob = compress(data)
    if decompress(blob) != data:
        sys.exit(f"round trip failed for {path.name}")
    raw += len(data)
    packed += len(blob)
ratio = raw / packed
print(f"compression ratio = {ratio:.2f}x (target {TARGET}x)")
sys.exit(0 if ratio >= TARGET else 1)
