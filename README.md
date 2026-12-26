# Fastest Run-Length Decoder in Python 3.13

[![make.fun competition](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![make.fun rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/mikeytenji/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![make.fun reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/mikeytenji/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

## How the decoder works

The program reads the whole encoded line once and hands the repetition
work to `_struct.pack`, a C routine whose string fields truncate an
overlong argument to the field width. Translating every letter byte to
`s` turns a chunk such as `a12b3` into the struct format `s12s3`, which
parses as field widths 1, 12 and 3. Feeding it a one-byte dummy followed
by a ready-made block of 8192 copies of each letter in the chunk yields
the dummy byte plus `a` twelve times and `b` three times; dropping the
first byte leaves exactly the decoded chunk. The letters for the
arguments come from a second translation that deletes the digits, mapped
through the prebuilt blocks with a C-level `map`.

Work proceeds in slices of 12288 input bytes, extended to the next letter
so a slice never splits a pair. Bounded slices keep each format string
and packed block cache-friendly while amortising call overhead; the
8192-byte blocks keep the prebuilt table small. If a count above 8192
pads its field with NUL bytes, only that slice is redone with blocks
sized to its largest count, so counts up to 1000000 stay exact.

The decoded slices are written with one `os.writev` call plus the final
newline. The garbage collector is disabled, since the program allocates
no cycles and exits right after writing.

## Measured

Against the previous 32768-byte-table, 6144-byte-slice version, this
version was about 5 percent faster in total subprocess time over the
six public examples plus ten hidden-like lines built from the published
test distributions (sum of per-test minima over five interleaved
repetitions), and about 10 percent faster on the public examples alone.
Correctness was fuzzed on 300 random lines including counts of 8192,
32768, 40000 and repeated letters, all byte-exact against a naive
decoder.
