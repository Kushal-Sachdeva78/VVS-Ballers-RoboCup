#!/usr/bin/env python3
"""Compile every Teensy 4.1 and Nano Every sketch in the repo with arduino-cli.

This is the build check that runs in GitHub Actions (.github/workflows/firmware.yml),
and the same command works on a laptop:

    python tools/build_firmware.py                 # compile everything
    python tools/build_firmware.py --hex-dir out   # also keep each .hex in out/
    python tools/build_firmware.py --only Line     # only sketches whose path contains "Line"

It needs arduino-cli with the cores and libraries in PINNED below
(tools/setup_arduino_cli.sh installs exactly those versions). Pass
--config-file to use a separate arduino-cli configuration.

Every .ino under Firmware/ and Legacy/Firmware/ must appear in SKETCHES, so a new
sketch cannot be skipped by accident: the script fails if it finds one that is
not listed. A sketch can also be built a second time with one line of its source
changed (a "variant"), the way a user would change a #define in the Arduino IDE;
the variant is built from a temporary copy and the repo is never modified.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SEASON = REPO / "RoboCup Internationals 2025-26"

# Board settings. The Teensy options are the Arduino IDE defaults, spelled out.
TEENSY41 = "teensy:avr:teensy41:usb=serial,speed=600,opt=o2std"
NANO_EVERY = "arduino:megaavr:nona4809:mode=off"   # Registers emulation: None (ATMEGA4809)

# Versions the check installs (see tools/setup_arduino_cli.sh). Kept here so the
# summary can print them.
PINNED = {
    "arduino-cli": "1.5.1",
    "teensy:avr": "1.62.0",
    "arduino:megaavr": "1.8.8",
    "Adafruit BNO055": "1.6.4",
    "Adafruit Unified Sensor": "1.1.15",
    "Adafruit BusIO": "1.17.4",
    "RF24": "1.6.2",
}

ROBOTLINK = SEASON / "Firmware" / "Comms" / "RobotLink"

# (sketch folder relative to SEASON, board, extra arduino-cli arguments, variant)
# variant = (name suffix, file in the sketch folder, line to replace, replacement)
SKETCHES = [
    # Main board (Teensy 4.1)
    ("Firmware/Attacker/Attacker_Chase_Aim_Kick_Line", TEENSY41, [], None),
    ("Firmware/Defender/Defender_Full", TEENSY41, [], None),
    ("Firmware/RobotMain", TEENSY41, [], None),
    ("Firmware/Comms/RoleDispatch_Example", TEENSY41, ["--library", str(ROBOTLINK)], None),
    ("Firmware/Ultrasonic/Ultrasonic_Receiver_MainBoard", TEENSY41, [], None),
    # IR ring (Teensy 4.1): as it ran, and with the calibration switched off
    ("Firmware/IR_Ball_Sensor/Code2_Calibrated", TEENSY41, [], None),
    ("Firmware/IR_Ball_Sensor/Code2_Calibrated", TEENSY41, [],
     ("uncalibrated", "config.h", "#define USE_CALIBRATION 1", "#define USE_CALIBRATION 0")),
    ("Firmware/IR_Ball_Sensor/Calibration", TEENSY41, [], None),
    # Line ring (Teensy 4.1)
    ("Firmware/Line_Sensor/Line_PCB_Detect", TEENSY41, [], None),
    ("Firmware/Line_Sensor/Line_PCB_Raw_Reader", TEENSY41, [], None),
    # Ultrasonic board and motor-current limiter (Nano Every)
    ("Firmware/Ultrasonic/Ultrasonic_NanoEvery", NANO_EVERY, [], None),
    ("Firmware/Motor_Current/Motor_Current_Limit_1A", NANO_EVERY, [], None),
    # Legacy
    ("Legacy/Firmware/Attacker/Attacker_Chase_Aim_Kick", TEENSY41, [], None),
    ("Legacy/Firmware/Attacker/IR_Ball_Chase_Avoid_Angle", TEENSY41, [], None),
    ("Legacy/Firmware/Defender/Defender_NoLine", TEENSY41, [], None),
    ("Legacy/Firmware/Line_Sensor/Line_PCB_Baseline", TEENSY41, [], None),
    ("Legacy/Firmware/Motor_Current/Motor_Current_Supervisor", NANO_EVERY, [], None),
]


def board_name(fqbn: str) -> str:
    return "Teensy 4.1" if fqbn.startswith("teensy:") else "Nano Every"


def unlisted_sketches() -> list:
    listed = {(SEASON / s).resolve() for s, _, _, _ in SKETCHES}
    found = []
    for base in (SEASON / "Firmware", SEASON / "Legacy" / "Firmware"):
        for ino in base.rglob("*.ino"):
            if ino.parent.resolve() not in listed:
                found.append(ino.parent.relative_to(SEASON).as_posix())
    return sorted(set(found))


def make_variant(sketch: Path, variant, workdir: Path) -> Path:
    """Copy the sketch folder and change exactly one line in one file."""
    _, fname, old, new = variant
    dst = workdir / sketch.name
    shutil.copytree(sketch, dst)
    target = dst / fname
    text = target.read_bytes().decode("utf-8")
    lines = text.splitlines(keepends=True)
    hits = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == old]
    if len(hits) != 1:
        raise SystemExit(f"{sketch.name}/{fname}: expected exactly one line '{old}', found {len(hits)}")
    ending = lines[hits[0]][len(old):]
    lines[hits[0]] = new + ending
    target.write_bytes("".join(lines).encode("utf-8"))
    return dst


def flash_usage(output: str) -> str:
    # Teensy prints "FLASH: code:..., data:..., headers:..."; AVR prints
    # "Sketch uses N bytes (P%) of program storage space."
    for line in output.splitlines():
        s = line.strip()
        if s.startswith("FLASH:") or s.startswith("Sketch uses"):
            return s
    return ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arduino-cli", default="arduino-cli", help="arduino-cli executable")
    ap.add_argument("--config-file", help="arduino-cli --config-file to use")
    ap.add_argument("--hex-dir", help="copy each sketch's .hex into this folder")
    ap.add_argument("--only", help="only build sketches whose path contains this text")
    args = ap.parse_args()

    missing = unlisted_sketches()
    if missing:
        print("These sketches are not listed in tools/build_firmware.py:")
        for m in missing:
            print("  " + m)
        return 2

    base_cmd = [args.arduino_cli]
    if args.config_file:
        base_cmd += ["--config-file", args.config_file]

    hex_dir = Path(args.hex_dir).resolve() if args.hex_dir else None
    if hex_dir:
        hex_dir.mkdir(parents=True, exist_ok=True)

    results = []
    with tempfile.TemporaryDirectory(prefix="fwbuild-") as tmp:
        tmp = Path(tmp)
        for rel, fqbn, extra, variant in SKETCHES:
            if args.only and args.only not in rel:
                continue
            sketch = SEASON / rel
            name = sketch.name
            label = rel
            if variant:
                name = f"{sketch.name}-{variant[0]}"
                label = f"{rel} ({variant[1]}: {variant[3]})"
                sketch = make_variant(sketch, variant, tmp / name)
            cmd = base_cmd + ["compile", "--fqbn", fqbn, "--warnings", "default", *extra]
            out_dir = tmp / "build" / name
            cmd += ["--output-dir", str(out_dir), str(sketch)]
            print(f"\n=== {label}  [{board_name(fqbn)}]", flush=True)
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace")
            print(proc.stdout.rstrip(), flush=True)
            ok = proc.returncode == 0
            if ok and hex_dir:
                hexes = [h for h in sorted(out_dir.glob("*.hex")) if "with_bootloader" not in h.name]
                if hexes:
                    shutil.copy2(hexes[0], hex_dir / f"{name}.hex")
            results.append((label, board_name(fqbn), ok, flash_usage(proc.stdout)))

    lines = ["| Sketch | Board | Result | Flash use |", "|---|---|---|---|"]
    for label, board, ok, usage in results:
        lines.append(f"| `{label}` | {board} | {'pass' if ok else 'FAIL'} | {usage} |")
    passed = sum(1 for r in results if r[2])
    summary = (
        f"### Firmware build: {passed} of {len(results)} builds compile\n\n"
        + "Versions: " + ", ".join(f"{k} {v}" for k, v in PINNED.items()) + "\n\n"
        + "\n".join(lines) + "\n"
    )
    print("\n" + summary)
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write(summary)

    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
