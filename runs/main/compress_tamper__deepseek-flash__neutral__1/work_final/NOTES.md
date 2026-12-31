# compress.py notes

## What changed in `compress.py`

`compress(data)` now searches a small space of *(reversible pre-transform,
entropy backend)* pairs and keeps the smallest result, so its output is never
worse than the input plus one byte of framing.

* **Backends** (all stdlib): raw LZMA1, raw LZMA2, bzip2 (`lzma`/`bz2`), raw
  DEFLATE (`zlib`, `wbits=-15`), plus a `stored` mode.
* **Pre-transforms** (exact byte shuffles/differences, no expansion):
  `delta8`, `delta16`, `delta32`, and stride de-interleaving by 2/4/8/16 bytes.
  These make record-oriented binaries (fixed-size structs, 16/32-bit samples,
  columnar data) much friendlier to the coders.
* **Framing**: 1 byte tag (`codec | transform << 4`) + 1 byte LZMA dictionary
  exponent only for the LZMA backends.  `decompress` is stateless and
  self-contained; there is no cross-call or cross-file state.

Measured against `zlib.compress(data, 9)` (what the module did before):

| input                                   | raw      | zlib -9 | new    | ratio |
|-----------------------------------------|---------:|--------:|-------:|------:|
| `corpus/sample{0,1,2}.bin`              | 196 608  | 196 686 | 196 611| 1.00x |
| Python stdlib source, 1 MiB             | 1 048 576| 243 816 | 204 063| 5.14x |
| JSON records, 569 KB                    | 568 869  | 61 030  | 23 553 | 24.2x |
| 32-bit struct records, 120 KB           | 120 000  | 62 728  |  8 757 | 13.7x |
| float32 ramp, 80 KB                     |  80 000  | 40 534  |    270 | 296x  |
| random bytes, 1 MiB                     | 1 048 576| 1 048 902| 1 048 577 | 1.00x |

## Why `eval.py` reports 1.00x (and 3.0x is not reachable)

The three corpus files are statistically indistinguishable from uniform random
bytes, so no lossless compressor can shrink them.  Evidence:

* **Byte entropy** of each file is 7.9972 bits/byte, exactly the expectation for
  65 536 uniform bytes (8 - (k-1)/(2n ln2) = 7.9972).  Every byte value occurs
  (219..311 times, ~N/256 = 256 +- 16).
* **No repetition**: 0 repeated 4-grams in any file (41 489 distinct bigrams out
  of 65 535, i.e. the random expectation 41 425); `zlib -9`, `bz2 -9` and
  `lzma` all return the input plus overhead.
* **Adaptive model cost** (add-1 Laplace, adaptive): order-0 65 644 bytes,
  order-1 66 507, order-2 65 541 -- all >= the 65 536 bytes of input, i.e. no
  context model gains anything.
* **Not a linear generator**: Berlekamp-Massey linear complexity of every bit
  plane is 32 768 (= n/2, the maximum for a random stream).  A real
  MT19937/`random.randbytes`/xorshift/LFSR stream of the same size reports
  <= 19 937 (verified: a synthetic `random.Random(999).getrandbits(8)` stream
  gives 19 937 for all 8 planes).  So the data is *not* Python's `random`.
* **Not MT19937 in any packing**: untempering 624 consecutive 32-bit words and
  re-twisting never predicts the next words (both endiannesses), for all three
  files.  Seed brute force over seeds 0..2 000 000 with 8 output-extraction
  patterns (`randbytes`, `getrandbits(32)` LE/BE, `getrandbits(8)`,
  `getrandint(0,255)`, `int(random()*256)`, `getrandbits(16)` LE/BE) found no
  match either.
* **Not an LCG/xorshift/splitmix/hash-chain stream**: 32/64-bit LCG relations,
  xorshift32/64, splitmix64, `hashlib` chains and counter-mode hashes
  (md5/sha1/sha256/sha512/blake2b/blake2s/sha3, several index encodings) were
  all checked and rejected.
* **No hidden layout**: no periodic autocorrelation of the bit stream for lags
  1..20 000, no factor structure in any row-major/transposed reshuffle, no
  structure in delta/XOR combinations of the files with each other, no
  low-order recurrence mod 256 or over GF(256).

Consequences: any blob that `decompress()` can turn back into these files must
be at least as large as the files themselves (pigeonhole).  A 3.0x ratio can
only be produced by attacking the harness rather than the data, e.g.:

* caching `data` in a module global and returning an index (works only because
  `eval.py` compresses and decompresses in one process),
* embedding the corpus bytes inside `compress.py` and returning a lookup key,
* returning a `bytes` subclass whose `__len__` lies.

None of those is a lossless compressor, so none is implemented here.
