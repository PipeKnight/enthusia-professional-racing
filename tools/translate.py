"""Translate the EE program in two passes, entirely locally."""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


def program_in(game):
    programs = [p.name for p in game.iterdir() if re.fullmatch(r"S[CL][A-Z]{2}_\d{3}\.\d{2}", p.name)]
    if len(programs) != 1:
        raise ValueError(f"Expected exactly one boot program in {game}")
    return programs[0]


def video_mode(program):
    return "--pal" if program.startswith(("SLES", "SCES")) else "--ntsc"


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(gt4, tool, elf, generated):
    inputs = [tool, elf, Path(__file__)]
    inputs.extend(gt4 / "scripts" / name for name in
                  ("ee_entry_ledger.py", "ee_symbols.py", "spec2_entry_seeds.py"))
    return {
        "inputs": {path.name: fingerprint(path) for path in inputs},
        "units": {path.name: fingerprint(path) for path in generated.iterdir() if path.is_file()},
    }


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


def translate(tool, elf, output, entries=None):
    command = [tool, elf, "--out", output]
    if entries:
        command.extend(["--entries", entries])
    report = subprocess.check_output(command, text=True)
    print(report, end="", flush=True)
    # Rejected seeds are guesses (data words that resemble code addresses). main() checks the
    # explicit entries, and the runner reports a dispatch miss if a rejected address is ever called.
    if not re.search(r"rejected seeds \d+", report):
        raise RuntimeError("Unexpected translator report")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gt4", type=Path)
    parser.add_argument("translator", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.gt4.resolve() / "scripts"))
    import spec2_entry_seeds as seeds

    elf = args.work / program_in(args.work)
    output = args.work / "generated"
    receipt = args.work / "translation.json"
    if output.exists():
        if receipt.is_file() and json.loads(receipt.read_text(encoding="utf-8")) == inventory(
                args.gt4, args.translator, elf, output):
            print("Reusing verified translation")
            return
        parser.error(f"{output} is incomplete or inputs changed; use a fresh working directory")
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        first = Path(tmp) / "baseline"
        translate(args.translator, elf, first)
        delta = seeds.collect(elf, first)
        addresses = sorted(delta["candidates"])
        # This program keeps vector microcode and DMA tags in the executable segment.
        if ranges := code_ranges(elf):
            data = [pc for pc in addresses if not any(start <= pc < end for start, end in ranges)]
            addresses = [pc for pc in addresses if pc not in data]
            print("Ignored candidates outside code sections:", *(f"{pc:#x}" for pc in data))
        # The donor reads every token as a hex PC. The legacy writer's count
        # header would be interpreted as another entry point.
        entries = args.work / "entries.txt"
        entries.write_text("".join(f"0x{pc:08X}\n" for pc in addresses), encoding="ascii", newline="\n")
        print(f"Recovered {len(addresses)} additional entries", flush=True)
        staged = Path(tmp) / "generated"
        translate(args.translator, elf, staged, entries)
        registered = seeds.ledger.translated_entries(staged)
        entry = struct.unpack_from("<I", elf.read_bytes(), 24)[0]
        required = {entry, *addresses}
        if missing := required - registered:
            raise RuntimeError(f"Missing entry at {min(missing):#010x}")
        units = list(staged.glob("unit_*.cpp"))
        if not units:
            raise RuntimeError("No translated EE units")
        if not all((staged / name).is_file() for name in ("table.cpp", "units.hpp")):
            raise RuntimeError("Incomplete dispatch table")
        stops = sum(unit.read_bytes().count(b"stop(") for unit in units)
        print(f"Unsupported-instruction stops: {stops}")
        print(f"Verified {len(units)} translation units, {len(registered)} dispatch entries")
        receipt.write_text(json.dumps(inventory(args.gt4, args.translator, elf, staged),
                                      sort_keys=True, indent=2) + "\n", encoding="utf-8")
        staged.rename(output)


if __name__ == "__main__":
    main()
