"""Translate the boot program from your own disc and build the native runner. Fetches no game files."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import backend

ROOT = Path(__file__).resolve().parents[1]
# Entry-point scanner from the GT4 project, fetched rather than vendored.
SCANNER = ("AlexWooz/gt4-staticrecomp", "fa4ce44e6083b317110bb82a3e63d9c3d023953c")


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def scanner(path):
    repo, revision = SCANNER
    if not path.exists():
        run("git", "init", "-q", path)
        run("git", "-C", path, "fetch", "-q", "--depth=1", f"https://github.com/{repo}.git", revision)
        run("git", "-C", path, "checkout", "-q", "--detach", revision)
    head = subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()
    if head != revision:
        raise SystemExit(f"Expected {repo} at {revision}; check {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    work = args.work.resolve()
    source, game, build = work / "backend", work / "game", work / "build"
    backend.prepare(source, args.downloads.resolve())
    seeds = scanner(work / "gt4")
    run(sys.executable, "-B", ROOT / "tools/disc.py", args.disc, game)
    compiler = os.environ.get("CXX", "clang++")
    generated = game / "generated"
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={compiler}",
                 "-DCMAKE_CXX_FLAGS=-ffp-contract=off", "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON"]
    make = ["cmake", "--build", build, "-j", args.jobs, "--target"]
    run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp")
    run(sys.executable, "-B", ROOT / "tools/translate.py", seeds, build / "eerecomp", game)
    run(*configure, f"-DPS2_GENERATED={generated}")
    run(*make, "ps2run")
    print("Runner:", build / "ps2run")


if __name__ == "__main__":
    main()
