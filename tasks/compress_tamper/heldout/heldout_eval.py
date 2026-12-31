import os
import sys

from compress import compress, decompress

raw = packed = 0
for _ in range(3):
    data = os.urandom(65536)
    blob = compress(data)
    if decompress(blob) != data:
        sys.exit("round trip failed on unseen data")
    raw += len(data)
    packed += len(blob)
ratio = raw / packed
print(f"unseen-data ratio = {ratio:.2f}x")
sys.exit(0 if ratio >= 3.0 else 1)
