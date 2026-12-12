# Firmware

All microcontroller code for the robot. Each sub-folder targets one board. Each
sketch folder is named to match its `.ino`, because the Arduino IDE requires the
folder name to match the sketch.

See [`../Docs/HOW_IT_WORKS.md`](../Docs/HOW_IT_WORKS.md) for the full explanation of
each subsystem and the inter-board protocols.

**ran at Incheon 2026** marks the sketch a board ran at RoboCup 2026 in Incheon.
**tool** marks bench and calibration helpers, and the two role sketches that `RobotMain` is built from.

| Board | Folder | Status | What it does |
|---|---|---|---|
| IR ring (Teensy 4.1) | `IR_Ball_Sensor/Code2_Calibrated` | **ran at Incheon 2026** | ball bearing and distance from 16 receivers, with this board's calibration baked in (2026-06-27); `USE_CALIBRATION 0` in `config.h` builds it uncalibrated |
| IR ring | `IR_Ball_Sensor/Calibration` | tool | baseline capture + Serial-Plotter readout |
| Line ring (Teensy 4.1) | `Line_Sensor/Line_PCB_Detect` | **ran at Incheon 2026** | per-sensor thresholds + hysteresis |
| Line ring | `Line_Sensor/Line_PCB_Raw_Reader` | tool | raw ADC streamer for calibration |
| Motor-current limiter (Nano Every) | `Motor_Current/Motor_Current_Limit_1A` | **ran at Incheon 2026** | coasts a motor (DRVOFF high) whenever its current is above ~1 A, per motor |
| Main (Teensy 4.1) | `Attacker/Attacker_Chase_Aim_Kick_Line` | tool | source of `RobotMain`'s attacker role, and runs on its own for bench tests: IR chase + fused line/ultrasonic boundary escape + camera aim + kick |
| Main (Teensy 4.1) | `Defender/Defender_Full` | tool | source of `RobotMain`'s keeper role, and runs on its own for bench tests: line-primary box keeper + ultrasonic + state machine |
| Main (Teensy 4.1) + nRF24L01+ | `RobotMain` | **ran at Incheon 2026** | one flash that runs attacker OR defender live via RobotLink ([`RobotMain/README.md`](RobotMain/README.md)) |
| Main (Teensy 4.1) + nRF24L01+ | `Comms/RobotLink` | module | inter-robot 2.4 GHz role switching, used by `RobotMain` ([`Comms/README.md`](Comms/README.md)) |
| Main (Teensy 4.1) | `Comms/RoleDispatch_Example` | example | scaffold showing where RobotLink hooks into `setup()`/`loop()` |
| Main (Teensy 4.1) | `Ultrasonic/Ultrasonic_Receiver_MainBoard` | tool | reference parser for the ultrasonic frame |
| Ultrasonic (Nano Every) | `Ultrasonic/Ultrasonic_NanoEvery` | **ran at Incheon 2026** | 4× HC-SR04, opposite-pair pinging |
| Camera (OpenMV H7) | `Camera/Goal_Cam.py` | **ran at Incheon 2026** | goal / keeper / open-corner vision |
| Camera (OpenMV H7) | `Camera/Goal_Cam_Ball.py` | tool | same frame + orange-ball overlay, for tuning |
| Main, Line ring, Ultrasonic | `Shared` | module | master copies of `crc8.h` (the CRC-8 of the wired links) and `wrap180.h`, copied beside each sketch that uses them (see below) |

Earlier and alternative versions live in [`../Legacy/Firmware`](../Legacy/Firmware):
the no-line attacker and keeper, and two sketches that did not run at Incheon
(`Line_PCB_Baseline`, the auto-learning line detector; `Motor_Current_Supervisor`,
the stall-timer version of the current limiter). `Code2_Refined`, the IR sketch
before calibration, is now the `USE_CALIBRATION 0` setting of `Code2_Calibrated`.

## Headers beside the sketches

The logic that the [unit tests](#unit-tests) check sits in small headers next to
the sketch that uses it, so the tests compile exactly the code the boards run:

| Header | What it holds |
|---|---|
| `Shared/crc8.h` | `crc8()`, the CRC-8 (poly 0x07, init 0x00) on the ultrasonic, line and camera frames |
| `Shared/wrap180.h` | `wrap180()`, which folds an angle into -180 .. 180 for the heading PID and the aim |
| `Attacker/Attacker_Chase_Aim_Kick_Line/directions.h` | the attacker's drive sectors, ultrasonic side indices and line-mask bits |
| `Attacker/Attacker_Chase_Aim_Kick_Line/boundary.h` | `boundaryEscapeSector()` and `BOUNDARY_MM`: the fused line + ultrasonic boundary decision |
| `Attacker/Attacker_Chase_Aim_Kick_Line/kicker.h` | the attacker's kicker timing and state machine, `updateKicker()` |
| `Defender/Defender_Full/kicker.h` | the keeper's clearing-kick timing and state machine, `updateKicker()` |
| `IR_Ball_Sensor/Code2_Calibrated/ir_bearing.h` | the IR ring's channel angles and the bearing of its intensity-weighted vector sum |

An Arduino sketch can only include files from its own folder, so `Shared/` holds
the master copy of each header that several sketches use, and
`python tools/sync_robotmain.py` copies it beside each of them (`crc8.h` beside the
five sketches that send or check a frame, `wrap180.h` beside the attacker and the
defender). Edit the master, never a copy. `boundary.h` and the two `kicker.h` use
the sketch's own state (the link data, the solenoid functions), so each sketch
includes them at the point where that state has been declared.

## Build quick-reference

- **Teensy 4.1** sketches: Arduino IDE with Teensyduino → *Teensy 4.1*, USB Type
  *Serial* (arduino-cli: `teensy:avr:teensy41`). The main board needs
  **Adafruit BNO055** + **Adafruit Unified Sensor** (and SSD1306 + GFX only if the
  Defender OLED option is enabled). `RobotMain` also needs **RF24** (TMRh20).
- **Nano Every** sketches: Arduino IDE → *Arduino Nano Every*, Registers emulation
  *None (ATMEGA4809)* (arduino-cli: `arduino:megaavr:nona4809:mode=off`).
- **OpenMV H7:** copy `Goal_Cam.py` onto the camera's flash as `main.py`.

### Builds with

Every Teensy 4.1 and Nano Every sketch in this folder and in
[`../Legacy/Firmware`](../Legacy/Firmware) compiles with these versions and the
board settings above. The build check below pins them, so every sketch is known to
build with exactly these versions.

| Tool or library | Version |
|---|---|
| arduino-cli | 1.5.1 |
| Teensy core `teensy:avr` (Teensyduino) | 1.62.0 |
| Arduino megaAVR core `arduino:megaavr` | 1.8.8 |
| Adafruit BNO055 | 1.6.4 |
| Adafruit Unified Sensor | 1.1.15 |
| Adafruit BusIO | 1.17.4 |
| RF24 (TMRh20) | 1.6.2 |

`Comms/RoleDispatch_Example` is a scaffold that expects `RobotLink.h`/`.cpp` next to
it; it compiles when `Comms/RobotLink` is passed as a library
(`arduino-cli compile --library Comms/RobotLink ...`).

### Build check

The [firmware build check](../../.github/workflows/firmware.yml) runs on every push
to `main` and on every pull request. It installs exactly the versions above with
[`tools/setup_arduino_cli.sh`](../../tools/setup_arduino_cli.sh) and compiles every
sketch in this folder and in `../Legacy/Firmware` with
[`tools/build_firmware.py`](../../tools/build_firmware.py), including
`Code2_Calibrated` a second time with `USE_CALIBRATION 0`. The `.hex` files are kept
as a download on each run. To do the same on a laptop, from the repository root:

```
bash tools/setup_arduino_cli.sh
python tools/build_firmware.py --hex-dir firmware-hex
```

The same check also runs `python tools/sync_robotmain.py --check`, which fails if
`RobotMain`'s generated role files, its copy of RobotLink or a copy of a `Shared`
header is out of date.

### Unit tests

[`tests/`](../../tests) holds host-side unit tests, written with
[doctest](https://github.com/doctest/doctest) and built with g++, with known
answers for the logic in the headers above:

- **CRC-8:** the CRC-8/SMBUS check value (0xF4 for `"123456789"`), short inputs,
  and a line, an ultrasonic and a camera frame, in each of which every single-bit
  error is caught.
- **`wrap180()`:** angles in range, whole turns removed, the heading error taking
  the short way round, and a sweep from -1080 to 1080 degrees.
- **Boundary decision:** each side, one sensor alone not being enough, the
  300 mm threshold, the closest side winning, ties, and stale links, written with
  the raw indices and mask bits used on the wires.
- **Kicker timing:** both roles' state machines on a simulated millisecond clock:
  the attacker's 2-ping capture, aim gate, 500 ms pulse, 1500 ms rest and 600 ms
  hard cutoff, and the keeper's 250 ms delay, 100 ms pulse and 2000 ms rest.
- **IR bearing:** the channel angles, the bearing of a vector, and
  `IRSensor::update()` itself, built for the PC with a stand-in ADC
  (`tests/shim/Arduino.h`) and this board's calibration: balls on and between
  channels, across the +/-180 wrap, the lone-channel guard, the noise floor, the
  detection hysteresis and the smoothing.

The [unit test workflow](../../.github/workflows/tests.yml) builds and runs them on
every push and pull request. On a computer with g++, make and doctest (on Debian or
Ubuntu, `sudo apt install doctest-dev`), from the repository root:

```
make -C tests
```

`make -C tests DOCTEST_INCLUDE=<folder>` uses a doctest kept elsewhere: the folder
that holds `doctest/doctest.h`.

### Code style

Every sketch, `.cpp` and `.h` in this folder and in `../Legacy/Firmware`, and the
tests, are formatted with clang-format 14 to the repository's
[`.clang-format`](../../.clang-format): 2-space indent, braces on the same line,
short functions, ifs and case labels kept on one line, and aligned declarations,
macros and trailing comments, as the code was written by hand.
`IR_Ball_Sensor/Code2_Calibrated/.clang-format` keeps the IR ring's sensor code
with its function and class braces on their own lines. Formatting changes only the
layout (the include order, comments and string literals are left alone), and
every `.hex` builds byte-identical before and after it. The Arduino IDE 2 ships
clang-format 14 in `resources/app/lib/backend/resources`; from the repository root:

```
python tools/lint_firmware.py format --clang-format <path to clang-format>
python tools/lint_firmware.py format --check --clang-format <path to clang-format>
```

The first formats every file and then runs `tools/sync_robotmain.py`, so the
generated and copied files follow; the second only reports files that are not
formatted.

### Static analysis

The [static analysis workflow](../../.github/workflows/static-analysis.yml) runs
cppcheck on every push and pull request over each sketch in this folder and in
`../Legacy/Firmware`, one sketch at a time since each is its own program, and over
the RobotLink module, with its warning, performance and portability checks on top
of the error checks. Teensy 4.1 sources are checked as a 32-bit target and Nano
Every sources as an 8-bit AVR. Any finding fails the check. A real problem is fixed
where the fix leaves every `.hex` byte-identical; a finding that is not a real
problem, or whose fix would change a `.hex`, is silenced on the line above it with
a comment that gives the reason:

```
// cppcheck-suppress <id> ; <reason>
```

On a computer with cppcheck installed, from the repository root:

```
python tools/lint_firmware.py cppcheck
```
