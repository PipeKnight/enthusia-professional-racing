"""Translate the boot program from your own disc and build the native runner. Fetches no game files."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import backend

ROOT = Path(__file__).resolve().parents[1]
# Never without -ffp-contract=off: fused operations round differently from the console. The runner compiles vector programs
# with the instructions it was built for itself (runtime/src/live_build.cpp).
FLAGS = {"sse2": "-ffp-contract=off", "sse4.1": "-msse4.1 -ffp-contract=off", "avx2": "-mavx2 -ffp-contract=off"}
# Entry-point scanner from the GT4 project, fetched rather than vendored.
SCANNER = ("AlexWooz/gt4-staticrecomp", "fa4ce44e6083b317110bb82a3e63d9c3d023953c")


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def best_for_this_pc(compiler):
    """The game is built on the PC that plays it, so the compiler can say what its processor has."""
    macros = subprocess.run([compiler, "-march=native", "-dM", "-E", "-x", "c++", os.devnull], capture_output=True, text=True).stdout
    return next((name for name, macro in (("avx2", "__AVX2__"), ("sse4.1", "__SSE4_1__")) if f"#define {macro} 1" in macros), "sse2")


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
    parser.add_argument("--cpu", choices=("auto", *FLAGS), default="auto",
                        help="instructions the runner may use; auto takes the best this PC has. sse2 builds in local/build, the "
                             "others beside it in build-sse4.1 and build-avx2")
    args = parser.parse_args()
    work = args.work.resolve()
    source, game = work / "backend", work / "game"
    backend.prepare(source, args.downloads.resolve())
    seeds = scanner(work / "gt4")
    run(sys.executable, "-B", ROOT / "tools/disc.py", args.disc, game)
    compiler = os.environ.get("CXX", "clang++")
    cpu = best_for_this_pc(compiler) if args.cpu == "auto" else args.cpu
    print("Processor instructions:", cpu, flush=True)
    build = work / ("build" if cpu == "sse2" else f"build-{cpu}")
    generated = game / "generated"

    def make(folder, cpu, generated, target):
        run("cmake", "-S", source, "-B", folder, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_CXX_COMPILER={compiler}",
            f"-DCMAKE_CXX_FLAGS={FLAGS[cpu]}", "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON", f"-DPS2_GENERATED={generated}")
        run("cmake", "--build", folder, "-j", args.jobs, "--target", target)

    # One translator for every kind of runner, so that they all compile the same generated code.
    make(work / "build", "sse2", "", "eerecomp")
    run(sys.executable, "-B", ROOT / "tools/translate.py", seeds, work / "build/eerecomp", game)
    make(build, cpu, generated, "ps2run")
    print("Runner:", build / "ps2run")


if __name__ == "__main__":
    main()
