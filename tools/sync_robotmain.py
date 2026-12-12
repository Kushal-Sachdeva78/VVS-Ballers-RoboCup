#!/usr/bin/env python3
"""Keep Firmware/RobotMain and the shared firmware headers in step with their sources.

RobotMain (the combined build that runs either role) must be a self-contained
Arduino sketch folder, so it carries four files that come from elsewhere:

  AttackerRole.cpp   generated from Firmware/Attacker/Attacker_Chase_Aim_Kick_Line
  DefenderRole.cpp   generated from Firmware/Defender/Defender_Full (+ its config.h)
  RobotLink.h/.cpp   copies of the master in Firmware/Comms/RobotLink

An Arduino sketch can only include files from its own folder, so the headers in
Firmware/Shared (crc8.h, wrap180.h) are also copied into each sketch folder that
uses them (SHARED_COPIES below).

Edit the canonical files, then run this script; never edit the copies.

  python tools/sync_robotmain.py          # rewrite any file that is out of date
  python tools/sync_robotmain.py --check  # change nothing; exit 1 if any is out of date

How the role files are generated, and nothing more:
  1. a fixed header: a "generated" notice, the library includes and
     #include "Roles.h"; for the defender, config.h is then inlined without
     its #include lines;
  2. an anonymous namespace holding the sketch, in which each
     #include "<file>" of a header in the sketch's own folder (other than
     config.h) is replaced by that header without its #include lines, and
     every other #include line is removed;
  3. setup() renamed roleSetup() and loop() renamed roleLoop();
  4. the namespace closed, then the three entry points declared in Roles.h
     (<role>Setup, <role>Loop, <role>SafeStop).

Run on the sources at the commit that added this script, it reproduces the
committed AttackerRole.cpp and DefenderRole.cpp byte for byte.

Line endings: sources are read with CRLF turned into LF and the outputs are
written with LF, which is how the files are stored in git.
"""
import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FW = REPO / "RoboCup Internationals 2025-26" / "Firmware"

ATTACKER_DIR = FW / "Attacker" / "Attacker_Chase_Aim_Kick_Line"
DEFENDER_DIR = FW / "Defender" / "Defender_Full"
ATTACKER_SRC = ATTACKER_DIR / "Attacker_Chase_Aim_Kick_Line.ino"
DEFENDER_SRC = DEFENDER_DIR / "Defender_Full.ino"
DEFENDER_CFG = DEFENDER_DIR / "config.h"
ROBOTMAIN = FW / "RobotMain"
ROBOTLINK_MASTER = FW / "Comms" / "RobotLink"

# Master copies in Firmware/Shared, and the sketch folders (under Firmware/) that
# carry an identical copy of each.
SHARED = FW / "Shared"
SHARED_COPIES = {
    "crc8.h": [
        "Attacker/Attacker_Chase_Aim_Kick_Line",
        "Defender/Defender_Full",
        "Line_Sensor/Line_PCB_Detect",
        "Ultrasonic/Ultrasonic_NanoEvery",
        "Ultrasonic/Ultrasonic_Receiver_MainBoard",
    ],
    "wrap180.h": [
        "Attacker/Attacker_Chase_Aim_Kick_Line",
        "Defender/Defender_Full",
    ],
}

LIB_INCLUDES = (
    "#include <Arduino.h>\n"
    "#include <Wire.h>\n"
    "#include <Adafruit_Sensor.h>\n"
    "#include <Adafruit_BNO055.h>\n"
    "#include <utility/imumaths.h>\n"
    '#include "Roles.h"\n'
)

ATTACKER_HEADER = (
    "// ============================================================================\n"
    "//  AttackerRole.cpp  -  GENERATED for the combined build (Firmware/RobotMain).\n"
    "//  CANONICAL SOURCE: Firmware/Attacker/Attacker_Chase_Aim_Kick_Line (unchanged);\n"
    "//  the headers in its folder are inlined where the sketch includes them.\n"
    "//  The body is wrapped in an anonymous namespace so it links alongside the\n"
    "//  defender in one firmware; it exposes attackerSetup()/Loop()/SafeStop().\n"
    "//  Edit the canonical sketch and re-generate; do not hand-edit this copy.\n"
    "// ============================================================================\n"
    + LIB_INCLUDES
)

DEFENDER_HEADER = (
    "// ============================================================================\n"
    "//  DefenderRole.cpp  -  GENERATED for the combined build (Firmware/RobotMain).\n"
    "//  CANONICAL SOURCE: Firmware/Defender/Defender_Full (unchanged); its config.h is\n"
    "//  inlined below so this translation unit is self-contained and its #defines\n"
    "//  cannot clash with the attacker's, and its other headers are inlined where\n"
    "//  the sketch includes them. Exposes defenderSetup()/Loop()/SafeStop().\n"
    "//  Edit the canonical sketch and re-generate; do not hand-edit this copy.\n"
    "// ============================================================================\n"
    + LIB_INCLUDES
)


def read_lf(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


LOCAL_INCLUDE = re.compile(r'\s*#include\s+"([^"]+)"')


def drop_includes(text: str) -> str:
    return "".join(line for line in text.splitlines(keepends=True)
                   if not line.lstrip().startswith("#include"))


def inline_local_headers(text: str, sketch_dir: Path) -> str:
    """Replace each #include "x.h" of a header in sketch_dir (not config.h) with
    that header's text, its own #include lines removed; drop every other #include."""
    out = []
    for line in text.splitlines(keepends=True):
        if not line.lstrip().startswith("#include"):
            out.append(line)
            continue
        m = LOCAL_INCLUDE.match(line)
        if m and m.group(1) != "config.h" and (sketch_dir / m.group(1)).is_file():
            header = drop_includes(read_lf(sketch_dir / m.group(1)))
            out.append(f"// ---- inlined from {sketch_dir.name}/{m.group(1)} ----\n")
            out.append(header if header.endswith("\n") else header + "\n")
    return "".join(out)


def rename_entry_points(text: str) -> str:
    out = []
    for line in text.splitlines(keepends=True):
        if line.startswith("void setup() {"):
            line = "void roleSetup() {" + line[len("void setup() {"):]
        elif line.startswith("void loop() {"):
            line = "void roleLoop() {" + line[len("void loop() {"):]
        out.append(line)
    return "".join(out)


def trailer(role: str) -> str:
    # The committed files end without a final newline.
    return ("\n"
            f"}} // anonymous namespace ({role})\n"
            "\n"
            f"void {role}Setup()    {{ roleSetup(); }}\n"
            f"void {role}Loop()     {{ roleLoop(); }}\n"
            f"void {role}SafeStop() {{ stopMotors(); solenoidOff(); }}   // motors off + relay released")


def attacker_role() -> str:
    body = rename_entry_points(inline_local_headers(read_lf(ATTACKER_SRC), ATTACKER_DIR))
    return ATTACKER_HEADER + "\nnamespace {\n" + body + trailer("attacker")


def defender_role() -> str:
    cfg = drop_includes(read_lf(DEFENDER_CFG))
    body = rename_entry_points(inline_local_headers(read_lf(DEFENDER_SRC), DEFENDER_DIR))
    return (DEFENDER_HEADER
            + "\n// ---- inlined from Defender_Full/config.h ----\n"
            + cfg + "\n\nnamespace {\n" + body + trailer("defender"))


def shared_copies() -> dict:
    masters = sorted(p.name for p in SHARED.glob("*.h"))
    unlisted = [m for m in masters if m not in SHARED_COPIES]
    if unlisted:
        raise SystemExit("Firmware/Shared headers missing from SHARED_COPIES in "
                         "tools/sync_robotmain.py: " + ", ".join(unlisted))
    files = {}
    for name, sketches in SHARED_COPIES.items():
        text = read_lf(SHARED / name)
        for sketch in sketches:
            files[FW / sketch / name] = text
    return files


def expected_files() -> dict:
    # The shared copies come first: the role files inline the attacker's and
    # defender's copies, so those must be current before the role files are made.
    files = shared_copies()
    files.update({
        ROBOTMAIN / "RobotLink.h": read_lf(ROBOTLINK_MASTER / "RobotLink.h"),
        ROBOTMAIN / "RobotLink.cpp": read_lf(ROBOTLINK_MASTER / "RobotLink.cpp"),
    })
    return files


def role_files() -> dict:
    return {
        ROBOTMAIN / "AttackerRole.cpp": attacker_role(),
        ROBOTMAIN / "DefenderRole.cpp": defender_role(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="change nothing; exit 1 if a generated or copied file is out of date")
    args = ap.parse_args()

    stale = []

    def sync(files: dict) -> None:
        for path, text in files.items():
            rel = path.relative_to(REPO).as_posix()
            if path.exists() and read_lf(path) == text:
                print(f"up to date   {rel}")
            elif args.check:
                stale.append(rel)
                print(f"OUT OF DATE  {rel}")
            else:
                path.write_bytes(text.encode("utf-8"))
                print(f"wrote        {rel}")

    sync(expected_files())
    # Built after the copies above are written, so they inline the current headers.
    sync(role_files())

    if stale:
        print("\nRun  python tools/sync_robotmain.py  and commit the result.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
