# Test results

What we measured on the robots, and the checks that run on the repository on every
push.

## Motor current at a stall

![Per-motor current during a 2 s stall: about 1.6 A with the limiter off, held between about 0.65 and 1.0 A with it on](media/Diagrams/Stall_Current_Graph.png)

**Motor current at a stall.** The current in one motor over the first two seconds of
a stalled wheel. Without the limiter it settles near 1.6 A. With it, a Nano Every
reads each driver's IPROPI current output and pulls DRVOFF at 1.0 A, so the current
stays between about 0.65 and 1.0 A
([`Motor_Current_Limit_1A`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Motor_Current/Motor_Current_Limit_1A)).
Logged at 10 readings a second with an earlier version of the limiter.

The limiter is described on the [Main board](boards/main.md#motor-current-limiter)
page.

## Ball bearing error against distance

![Mean bearing error against ball distance: the IR ring alone reaches about 19 degrees at 10 cm; fused with the camera it stays near 3.5 to 5 degrees](media/Diagrams/Bearing_Error_Graph.png)

**Ball bearing error against distance.** The mean bearing error of the IR ring alone
and of the ring fused with the camera, from 10 to 120 cm. The ring alone is worst
with the ball close (about 19° at 10 cm); fused with the camera the error stays near
3.5-5° across the whole range.
Logged at 10 readings a second with an earlier version of the code.

How the ring computes the bearing and how the camera cross-checks it are on the
[IR ring](boards/ir.md#how-it-finds-the-ball) and [Firmware](firmware.md#camera)
pages. Both measurements check fixes for problems listed in the season's
[lessons](history.md#lessons-and-next-version).

## Automated checks

[![Firmware build](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/firmware.yml/badge.svg?branch=main)](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/firmware.yml)
[![Board checks](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/boards.yml/badge.svg?branch=main)](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/boards.yml)
[![Documentation](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/docs.yml/badge.svg?branch=main)](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/docs.yml)
[![Unit tests](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/tests.yml)
[![Static analysis](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/static-analysis.yml/badge.svg?branch=main)](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/static-analysis.yml)

These run in GitHub Actions on every push to `main` and on every pull request. The unit
tests and the static analysis also run on pushes to any branch.

| Check | What it does | Run it on a laptop |
|---|---|---|
| [Firmware build](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/.github/workflows/firmware.yml) | Installs the pinned cores and libraries and compiles every Teensy 4.1 and Nano Every sketch, including the legacy ones, and `Code2_Calibrated` a second time with `USE_CALIBRATION 0`; keeps the `.hex` files as a download. Also fails if `RobotMain`'s generated role files or its copy of RobotLink or of a Shared header, or the BOM CSV, are out of date. | `bash tools/setup_arduino_cli.sh`, then `python tools/build_firmware.py --hex-dir firmware-hex`, `python tools/sync_robotmain.py --check` and `python tools/bom_to_csv.py --check` |
| [Board checks](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/.github/workflows/boards.yml) | Runs KiCad 10.0.4 ERC on each schematic and DRC on each board, including the comparison with its schematic; any error fails the check. Exports each board's schematic PDF, BOM, Gerbers with drill files, 3D renders and an interactive BOM of each board as a download. | `python tools/kicad_checks.py --export` |
| [Unit tests](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/.github/workflows/tests.yml) | Builds `tests/` with g++ and doctest and runs known-answer tests for the link CRC-8, `wrap180()`, the attacker's boundary decision, both kickers and the IR bearing. | `make -C tests` |
| [Static analysis](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/.github/workflows/static-analysis.yml) | cppcheck's warning, performance and portability checks over every sketch and RobotLink; any finding fails. | `python tools/lint_firmware.py cppcheck` |
| [Documentation](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/.github/workflows/docs.yml) | Makes the schematic PDFs and interactive BOMs, builds this site with `mkdocs build --strict` (any warning, such as a broken link, fails it); on `main` it also publishes it. | `python tools/docs_kicad.py`, then `mkdocs build --strict` |

ERC reports no errors on any schematic, and DRC reports no errors on any board. The
[PCB README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/README.md#board-checks)
lists the warnings the checks still report and the schematic-parity differences each
board excludes, with the reason for each.
