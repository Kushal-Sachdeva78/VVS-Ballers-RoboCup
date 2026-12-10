#!/usr/bin/env python3
"""Keep Firmware/RobotMain in step with its canonical sources.

RobotMain (the combined build that runs either role) must be a self-contained
Arduino sketch folder, so it carries four files that come from elsewhere:

  AttackerRole.cpp   generated from Firmware/Attacker/Attacker_Chase_Aim_Kick_Line
  DefenderRole.cpp   generated from Firmware/Defender/Defender_Full (+ its config.h)
  RobotLink.h/.cpp   copies of the master in Firmware/Comms/RobotLink

Edit the canonical files, then run this script; never edit the copies.

  python tools/sync_robotmain.py          # rewrite any of the four files that is out of date
  python tools/sync_robotmain.py --check  # change nothing; exit 1 if any is out of date

How the role files are generated, and nothing more:
  1. a fixed header: a "generated" notice, the library includes and
     #include "Roles.h"; for the defender, config.h is then inlined without
     its #include lines;
  2. an anonymous namespace holding the sketch with its #include lines removed;
  3. setup() renamed roleSetup() and loop() renamed roleLoop();
  4. the namespace closed, then the three entry points declared in Roles.h
     (<role>Setup, <role>Loop, <role>SafeStop).

Run on the sources at the commit that added this script, it reproduces the
committed AttackerRole.cpp and DefenderRole.cpp byte for byte.

Line endings: sources are read with CRLF turned into LF and the outputs are
written with LF, which is how the files are stored in git.
"""
import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FW = REPO / "RoboCup Internationals 2025-26" / "Firmware"

ATTACKER_SRC = FW / "Attacker" / "Attacker_Chase_Aim_Kick_Line" / "Attacker_Chase_Aim_Kick_Line.ino"
DEFENDER_SRC = FW / "Defender" / "Defender_Full" / "Defender_Full.ino"
DEFENDER_CFG = FW / "Defender" / "Defender_Full" / "config.h"
ROBOTMAIN = FW / "RobotMain"
ROBOTLINK_MASTER = FW / "Comms" / "RobotLink"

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
    "//  CANONICAL SOURCE: Firmware/Attacker/Attacker_Chase_Aim_Kick_Line (unchanged).\n"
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
    "//  cannot clash with the attacker's. Exposes defenderSetup()/Loop()/SafeStop().\n"
    "//  Edit the canonical sketch and re-generate; do not hand-edit this copy.\n"
    "// ============================================================================\n"
    + LIB_INCLUDES
)


def read_lf(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def drop_includes(text: str) -> str:
    return "".join(line for line in text.splitlines(keepends=True)
                   if not line.lstrip().startswith("#include"))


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
    body = rename_entry_points(drop_includes(read_lf(ATTACKER_SRC)))
    return ATTACKER_HEADER + "\nnamespace {\n" + body + trailer("attacker")


def defender_role() -> str:
    cfg = drop_includes(read_lf(DEFENDER_CFG))
    body = rename_entry_points(drop_includes(read_lf(DEFENDER_SRC)))
    return (DEFENDER_HEADER
            + "\n// ---- inlined from Defender_Full/config.h ----\n"
            + cfg + "\n\nnamespace {\n" + body + trailer("defender"))


def expected_files() -> dict:
    return {
        ROBOTMAIN / "AttackerRole.cpp": attacker_role(),
        ROBOTMAIN / "DefenderRole.cpp": defender_role(),
        ROBOTMAIN / "RobotLink.h": read_lf(ROBOTLINK_MASTER / "RobotLink.h"),
        ROBOTMAIN / "RobotLink.cpp": read_lf(ROBOTLINK_MASTER / "RobotLink.cpp"),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="change nothing; exit 1 if a RobotMain file is out of date")
    args = ap.parse_args()

    stale = []
    for path, text in expected_files().items():
        rel = path.relative_to(REPO).as_posix()
        if path.exists() and read_lf(path) == text:
            print(f"up to date   {rel}")
        elif args.check:
            stale.append(rel)
            print(f"OUT OF DATE  {rel}")
        else:
            path.write_bytes(text.encode("utf-8"))
            print(f"wrote        {rel}")

    if stale:
        print("\nRun  python tools/sync_robotmain.py  and commit the result.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
