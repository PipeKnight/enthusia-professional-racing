"""Make tools/entries.txt: code addresses that the translator does not find by itself, such as function pointers in data."""
import argparse
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


def code_ranges(elf):
    """Address ranges of the C and C++ code sections, or None if the program has no section names."""
    data = elf.read_bytes()
    table = struct.unpack_from("<I", data, 32)[0]
    count, names = struct.unpack_from("<HH", data, 48)
    if not count or table + 40 * count > len(data):
        return None
    sections = [struct.unpack_from("<10I", data, table + 40 * i) for i in range(count)]
    base = sections[names][4]
    found = []
    for section in sections:
        name = data[base + section[0]:data.index(b"\0", base + section[0])]
        if section[3] and name.startswith((b".text", b".gnu.linkonce.t.")):
            found.append((section[3], section[3] + section[5]))
    return found or None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", type=Path, help="scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e")
    parser.add_argument("translator", type=Path, help="eerecomp, from tools/build.py --tools-only")
    parser.add_argument("program", type=Path)
    parser.add_argument("entries", type=Path, help="list to write")
    args = parser.parse_args()
    sys.path.insert(0, str(args.scripts.resolve()))
    import spec2_entry_seeds as seeds
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([args.translator, args.program, "--out", temp], stdin=subprocess.DEVNULL, check=True, stdout=subprocess.DEVNULL)
        found = sorted(seeds.collect(args.program, Path(temp))["candidates"])
    # This program keeps vector microcode and DMA tags in the executable segment.
    if ranges := code_ranges(args.program):
        data = [pc for pc in found if not any(start <= pc < end for start, end in ranges)]
        found = [pc for pc in found if pc not in data]
        print("Ignored outside the code sections:", *(f"{pc:#x}" for pc in data))
    args.entries.write_text("".join(f"{pc:x}\n" for pc in found), newline="\n")
    print(f"{len(found)} entries")


if __name__ == "__main__":
    main()
