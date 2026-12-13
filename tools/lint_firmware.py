#!/usr/bin/env python3
"""Format the firmware with clang-format, and check it with cppcheck.

  python tools/lint_firmware.py format           # rewrite the files in the repository style
  python tools/lint_firmware.py format --check   # change nothing; exit 1 if a file is not formatted
  python tools/lint_firmware.py cppcheck         # static analysis; exit 1 on any finding

The files are every .ino, .cpp and .h under the season's Firmware/ and
Legacy/Firmware/, and the host tests in tests/. The files that
tools/sync_robotmain.py writes are left to it: RobotMain's AttackerRole.cpp,
DefenderRole.cpp and copy of RobotLink, and the copies of the Firmware/Shared
headers beside the sketches. `format` runs sync_robotmain.py afterwards, so
they follow the formatted sources.

clang-format: the style (.clang-format, plus one in IR_Ball_Sensor/Code2_Calibrated)
is written for clang-format 14, the version the Arduino IDE 2 ships in
resources/app/lib/backend/resources. Other versions can lay out a few lines
differently, so the script warns if it finds another one. Point it at a binary
with --clang-format or the CLANG_FORMAT environment variable.

cppcheck: the warning, performance and portability checks, with error checks
always on, run once per sketch (each sketch is its own program) and once for the
RobotLink module. Teensy 4.1 sources are checked as a 32-bit target
(--platform=unix32) and Nano Every sources as an 8-bit AVR (--platform=avr8);
the board of each sketch comes from tools/build_firmware.py. The tests are not
checked. A finding that is not a real problem is silenced where it is, with a
comment on the line above that gives the reason:
  // cppcheck-suppress <id> ; <reason>
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SEASON = REPO / "RoboCup Internationals 2025-26"
FW = SEASON / "Firmware"
LEGACY_FW = SEASON / "Legacy" / "Firmware"
TESTS = REPO / "tests"
CLANG_FORMAT_MAJOR = 14

sys.path.insert(0, str(REPO / "tools"))
import build_firmware  # noqa: E402  (SKETCHES: each sketch's board)
import sync_robotmain  # noqa: E402  (which files it generates or copies)


def generated_files() -> set:
    files = {sync_robotmain.ROBOTMAIN / "AttackerRole.cpp", sync_robotmain.ROBOTMAIN / "DefenderRole.cpp",
             sync_robotmain.ROBOTMAIN / "RobotLink.h", sync_robotmain.ROBOTMAIN / "RobotLink.cpp"}
    for name, sketches in sync_robotmain.SHARED_COPIES.items():
        files.update(FW / sketch / name for sketch in sketches)
    return {f.resolve() for f in files}


def source_files() -> list:
    skip = generated_files()
    files = []
    for base in (FW, LEGACY_FW, TESTS):
        files += [p for p in base.rglob("*") if p.suffix in (".ino", ".cpp", ".h") and p.resolve() not in skip
                  and "third_party" not in p.relative_to(base).parts]   # e.g. a copy of doctest
    return sorted(files)


# --------------------------------------------------------------------------- format
def clang_format_binary(arg: str) -> str:
    exe = arg or os.environ.get("CLANG_FORMAT") or "clang-format"
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        sys.exit(f"clang-format not found ({exe}); pass --clang-format or set CLANG_FORMAT")
    m = re.search(r"version (\d+)\.", out)
    if not m or int(m.group(1)) != CLANG_FORMAT_MAJOR:
        print(f"warning: {out.strip()}; the style is written for clang-format {CLANG_FORMAT_MAJOR}")
    return exe


def run_format(args) -> int:
    exe = clang_format_binary(args.clang_format)
    bad = []
    for path in source_files():
        rel = path.relative_to(REPO).as_posix()
        # .ino is not a C++ extension to clang-format: name the file .cpp so it
        # formats it as C++ (the style file is still found from the real folder).
        cmd = [exe, "--style=file", f"--assume-filename={path.with_suffix('.cpp')}"]
        src = path.read_bytes()
        out = subprocess.run(cmd, input=src, capture_output=True, check=True).stdout
        if out == src:
            continue
        if args.check:
            bad.append(rel)
            print(f"not formatted  {rel}")
        else:
            path.write_bytes(out)
            print(f"formatted      {rel}")
    if args.check:
        if bad:
            print("\nRun  python tools/lint_firmware.py format  and commit the result.")
            return 1
        print("every firmware and test file is formatted")
        return 0
    # Bring RobotMain's role files and the shared-header copies up to date.
    return subprocess.run([sys.executable, str(REPO / "tools" / "sync_robotmain.py")]).returncode


# --------------------------------------------------------------------------- cppcheck
CPPCHECK_ARGS = [
    "--enable=warning,performance,portability",
    "--language=c++",
    "--inline-suppr",
    "--suppress=missingIncludeSystem",   # the Arduino cores are not given to cppcheck
    "--quiet",
    "--template={file}:{line}:{column}: {severity}: {message} [{id}]",
]
PLATFORMS = {  # board -> cppcheck platform and C++ standard of its core
    build_firmware.TEENSY41: ("unix32", "c++17"),
    build_firmware.NANO_EVERY: ("avr8", "c++11"),
}
FINDING = re.compile(r":\d+:\d+: (error|warning|style|performance|portability): ")


def cppcheck_programs() -> list:
    """(folder, platform, std, sources) for each program to check: every sketch
    folder, with the board build_firmware.SKETCHES gives it, and the RobotLink
    module (Teensy 4.1). Each one is checked on its own: they are separate
    programs, and two sketches that each define their own UltrasonicData must not
    be taken for one program with two clashing definitions."""
    board_of = {(SEASON / rel).resolve(): fqbn for rel, fqbn, _, _ in build_firmware.SKETCHES}
    board_of[(FW / "Comms" / "RobotLink").resolve()] = build_firmware.TEENSY41
    skip = generated_files()
    folders = {}
    for base in (FW, LEGACY_FW):
        for path in sorted(base.rglob("*")):
            if path.suffix in (".ino", ".cpp") and path.resolve() not in skip:
                folders.setdefault(path.parent, []).append(path)
    programs = []
    for folder, files in sorted(folders.items()):
        fqbn = board_of.get(folder.resolve())
        if fqbn is None:
            sys.exit(f"no board known for {folder.relative_to(REPO).as_posix()}: add the sketch to "
                     "tools/build_firmware.py")
        programs.append((folder, *PLATFORMS[fqbn], files))
    return programs


def run_cppcheck(args) -> int:
    try:
        version = subprocess.run([args.cppcheck, "--version"], capture_output=True, text=True,
                                 check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit(f"cppcheck not found ({args.cppcheck})")
    print(version)
    findings, checked = [], 0
    for folder, platform, std, files in cppcheck_programs():
        cmd = [args.cppcheck, *CPPCHECK_ARGS, f"--platform={platform}", f"--std={std}",
               *[str(f) for f in files]]
        print(f"{folder.relative_to(SEASON).as_posix()}  ({platform}, {len(files)} file(s))", flush=True)
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        output = (proc.stdout + proc.stderr).strip()
        if output:
            print(output)
        if proc.returncode != 0:
            print(f"cppcheck exited with {proc.returncode}")
            return proc.returncode
        findings += [line for line in output.splitlines() if FINDING.search(line)]
        checked += len(files)
    if findings:
        print(f"\ncppcheck: {len(findings)} finding(s) in {checked} files. Fix each one, or if it is not a "
              "real problem, silence it on the line above with  // cppcheck-suppress <id> ; <reason>")
        return 1
    print(f"\ncppcheck: no findings in {checked} files")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("format", help="format the firmware and tests with clang-format")
    f.add_argument("--check", action="store_true", help="change nothing; exit 1 if a file is not formatted")
    f.add_argument("--clang-format", default="", help="clang-format executable")
    c = sub.add_parser("cppcheck", help="check the firmware with cppcheck")
    c.add_argument("--cppcheck", default="cppcheck", help="cppcheck executable")
    args = ap.parse_args()
    return run_format(args) if args.cmd == "format" else run_cppcheck(args)


if __name__ == "__main__":
    sys.exit(main())
