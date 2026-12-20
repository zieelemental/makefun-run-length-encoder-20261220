"""Run-length encoder: aaabbc -> a3b2c1.

Reads the only file in /input (or argv[1]) and writes the encoding
to /output/<id>.out (or argv[2]/<id>.out).  Each maximal run of a
lowercase letter becomes the letter plus its decimal length.

The large tests are many short runs (average length about 4.5), so
the main path is one pass over the input bytes emitting precomputed
letter+count pieces.  A small sample routes two extreme shapes to
cheaper paths: almost-all-singletons (boundary mask via big-int
arithmetic, counts by C-level replace passes) and very long runs
(itertools.groupby).  Standard library only, no network.
"""

import os
import sys

_MASK_TABLE = bytes([0] + [1] * 255)  # nonzero byte -> 1, zero -> 0


def _pieces():
    """b'<letter><count>' pieces for counts below 64, indexed by
    [letter_byte][count]; non-letter rows share a dummy."""
    dummy = [b""] * 64
    table = [dummy] * 256
    for letter in range(97, 123):
        table[letter] = [bytes([letter]) + str(n).encode() for n in range(64)]
    return table


def _encode_plain(data, table):
    out = bytearray()
    prev = data[0]
    count = 0
    for byte in data:
        if byte == prev:
            count += 1
        else:
            try:
                out += table[prev][count]
            except IndexError:  # run of 64 or more
                out += bytes([prev]) + str(count).encode()
            prev = byte
            count = 1
    try:
        out += table[prev][count]
    except IndexError:
        out += bytes([prev]) + str(count).encode()
    return out


def _encode_groupby(data, table):
    from itertools import groupby

    out = bytearray()
    for letter, group in groupby(data):
        count = len(list(group))
        try:
            out += table[letter][count]
        except IndexError:
            out += bytes([letter]) + str(count).encode()
    return out


def _encode_singletons(data):
    """Nearly-all-singleton path.  Byte i of X ^ (X >> 8) is nonzero
    exactly where a run ends, giving a 0/1 boundary mask.  Replace
    passes consume one zero per pass and bump the marker digit to
    count each run; only used when no run exceeds length 4.
    Letters are the input bytes at boundary positions.  Returns
    None if a longer run is present."""
    n = len(data)
    x = int.from_bytes(data, "little")
    mask = (x ^ (x >> 8)).to_bytes(n, "little").translate(_MASK_TABLE)
    if b"\x00\x00\x00\x00" in mask:  # a run of length 5 or more
        return None
    counts = mask
    marker = 1
    while b"\x00" in counts:
        nxt = 50 if marker == 1 else marker + 1  # '2', then '3', '4'
        counts = counts.replace(b"\x00" + bytes([marker]), bytes([nxt]))
        marker = nxt
    counts = counts.replace(b"\x01", b"1")
    letters = (
        (x & (int.from_bytes(mask, "little") * 255))
        .to_bytes(n, "little")
        .translate(None, delete=b"\x00")
    )
    out = bytearray(2 * len(counts))
    out[0::2] = letters
    out[1::2] = counts
    return out


def _sample_average_run(data):
    """Average run length from three 4 KiB samples (start, middle,
    end), counted with a boundary mask on the sample."""
    mid = len(data) // 2
    sample = data[:4096] + data[mid - 2048:mid + 2048] + data[-4096:]
    x = int.from_bytes(sample, "little")
    mask = (x ^ (x >> 8)).to_bytes(len(sample), "little").translate(_MASK_TABLE)
    return len(sample) / mask.count(b"\x01")


def encode(data):
    if len(data) >= 50000:
        average = _sample_average_run(data)
        if average <= 1.35:
            result = _encode_singletons(data)
            if result is not None:
                return result
        elif average >= 16:
            return _encode_groupby(data, _pieces())
    return _encode_plain(data, _pieces())


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else "/input"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read().rstrip(b"\r\n")
    out = encode(data) if data else bytearray()
    out += b"\n"
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as handle:
        handle.write(out)


if __name__ == "__main__":
    main()
