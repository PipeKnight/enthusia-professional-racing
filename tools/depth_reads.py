"""Find where a game reads pixels of the graphics memory back, and which code uses the place in main memory they go to.

A read makes the program wait for the drawing thread and the graphics card. If only one function looks at the values, and only later,
the wait can move there: LATE_DEPTH in tools/build.py, patches/late-depth.patch.

  1. PS2_TRACE_DOWNLOADS=1 prints every read: size, format, frame. PS2_READBACK_LOG=1 prints the slow ones.
  2. depth_reads.py PROGRAM            functions that turn the bus round (BUSDIR) and, two levels up, who calls them
  3. look at the caller for the place in main memory, then
     depth_reads.py PROGRAM 4EC8B0 C0  every instruction that forms an address in there, and the start of its function
  4. exactly one function: CODE,DATA,BYTES is what it prints. An address the game computes in another way is not found: compare the states of
     a run with PS2_LATE_DEPTH=0 and one with PS2_LATE_DEPTH=test as well.
"""
import argparse
from pathlib import Path
import struct

BUSDIR = 0x12001040


def segments(elf):
    table, count = struct.unpack_from("<I", elf, 28)[0], struct.unpack_from("<H", elf, 44)[0]
    for i in range(count):
        kind, offset, address, _, size = struct.unpack_from("<5I", elf, table + 32 * i)
        if kind == 1:
            yield address, struct.unpack_from(f"<{size // 4}I", elf, offset)


def scan(elf, first, size):
    """The instructions that form an address in first..first+size with lui and a low half, as (address, function start)."""
    found = []
    for base, words in segments(elf):
        high, start = {}, base
        for i, word in enumerate(words):
            here, op, rs, rt, low = base + 4 * i, word >> 26, word >> 21 & 31, word >> 16 & 31, word & 0xFFFF
            if i > 1 and words[i - 2] == 0x03E00008:  # jr ra and its delay slot end a function; zeros fill up to the next
                high, start = {}, here
            if start == here and not word:
                start = here + 4
            signed = low - (low >> 15 << 16)
            if op == 15:
                high[rt] = low << 16
                continue
            if rs in high and (op in (9, 13, 25) or op >= 26):
                target = (high[rs] + (low if op == 13 else signed)) & 0xFFFFFFFF
                if first <= target < first + size:
                    found.append((here, start))
                if op in (9, 13, 25) and rt == rs:
                    high[rt] = target if op != 13 else high[rs] | low
    return found


def callers(elf, starts):
    return {(base + 4 * i, (word & 0x3FFFFFF) << 2) for base, words in segments(elf) for i, word in enumerate(words)
            if word >> 26 in (2, 3) and (word & 0x3FFFFFF) << 2 in starts}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("program", type=Path, help="the game's program (ELF), such as local/game/SLUS_209.67")
    parser.add_argument("address", nargs="?", type=lambda v: int(v, 16), help="hexadecimal")
    parser.add_argument("size", nargs="?", type=lambda v: int(v, 16), default=0x10, help="hexadecimal, in bytes")
    args = parser.parse_args()
    elf = args.program.read_bytes()
    if args.address is None:
        starts = sorted(function_starts(elf))
        level = {start for _, start in scan(elf, BUSDIR, 4)}
        print("sets BUSDIR:", *(f"{a:X}" for a in sorted(level)))
        for _ in range(2):
            calls = callers(elf, level)
            for at, to in sorted(calls, key=lambda c: (c[1], c[0])):
                print(f"  {to:X} is called at {at:X}")
            level = {at for at, _ in calls} - level
            level = {max((s for s in starts if s <= at), default=0) for at in level}
        return
    found = scan(elf, args.address, args.size)
    for at, start in found:
        print(f"{at:X} in the function at {start:X}")
    if len({start for _, start in found}) == 1:
        print(f"one function: {found[0][1]:X},{args.address:X},{args.size:X}")
    else:
        print("not one function: the wait has to stay at the read")


def function_starts(elf):
    for base, words in segments(elf):
        start = base
        for i, word in enumerate(words):
            if i > 1 and words[i - 2] == 0x03E00008:
                start = base + 4 * i
            if start == base + 4 * i and not word:
                start += 4
            elif start == base + 4 * i:
                yield start


if __name__ == "__main__":
    main()
