import gc
import os
from _struct import pack

gc.disable()

# One ready-made block of 8192 copies per letter, indexed by byte value.
# 8192 measured faster than 32768 in subprocess timing: the smaller table
# stays cache-resident while pack truncates each block to its count.
TAB = [b""] * 97 + [bytes([c]) * 8192 for c in range(97, 123)]
TO_S = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b"s" * 26)
DIGITS = b"0123456789"
TO_SP = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)

name = os.listdir("/input")[0]
fd = os.open("/input/" + name, 0)
body = os.read(fd, os.fstat(fd).st_size)
os.close(fd)
if body[-1:] == b"\n":
    body = body[:-1]

# Slice the input so each struct format stays bounded; a slice is
# extended to the next letter so it never splits a letter/count pair.
parts = []
pos = 0
total = len(body)
while pos < total:
    end = pos + 12288
    if end > total:
        end = total
    while end < total and not 97 <= body[end] <= 122:
        end += 1
    chunk = body[pos:end]
    pos = end
    args = [b"x"]
    args.extend(map(TAB.__getitem__, chunk.translate(None, DIGITS)))
    packed = pack(chunk.translate(TO_S) + b"s", *args)
    if bytes(1) in packed:
        # A count above 8192 padded its field with NUL bytes: redo only
        # this chunk with blocks sized to its largest count.
        biggest = max(map(int, chunk.translate(TO_SP).split()))
        wide = {c: bytes([c]) * biggest for c in set(chunk) if 97 <= c <= 122}
        args = [b"x"]
        args.extend(map(wide.__getitem__, chunk.translate(None, DIGITS)))
        parts.append(memoryview(pack(chunk.translate(TO_S) + b"s", *args))[1:])
    else:
        parts.append(memoryview(packed)[1:])

stem = name[:-3] if name.endswith(".in") else name
out_fd = os.open("/output/" + stem + ".out", 577)
os.writev(out_fd, parts + [b"\n"])
os.close(out_fd)
