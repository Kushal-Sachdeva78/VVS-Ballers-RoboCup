# PCB

KiCad sources, Gerbers, drill and job files for every board, plus human-readable
wiring and ready-to-order fab packages.

| Folder | Board | Contents | View in the browser |
|---|---|---|---|
| `Main/` | Main board (Teensy 4.1 carrier) | KiCad source + Gerbers — drivers, IMU, links, kicker relay (Main_PCB 2.0) | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_pcb) |
| `IR/` | IR ball ring | 16× TSSP58038 + Teensy | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_pcb) |
| `Line/` | Line ring | 4× QTR-MD-05A + Teensy | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_pcb) |
| `Ultrasonic/` | Ultrasonic board | 4× HC-SR04 + Nano Every | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_pcb) |
| `Power/` | Power board | 12 V / 5 V / 3.3 V rails + 48 V solenoid boost (see the note on `24V_Out1` below) | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_pcb) |
| `Wiring/` | — | **wiring PDFs** for the Main, Power, IR and Line boards (the netlist in plain language) | — |
| `Fabrication/` | — | ready-to-order Gerber **zips** | — |

The previous main board revision is archived in
[`../Legacy/PCB/Main_v1`](../Legacy/PCB/Main_v1) ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Legacy/PCB/Main_v1/Main_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Legacy/PCB/Main_v1/Main_PCB.kicad_pcb)).

The view links open the KiCad files from this repository in
[KiCanvas](https://kicanvas.org), a viewer that runs in the browser (nothing to
install).

## Power board: the `24V_Out1` label

The step-up converter's output terminal on the Power PCB is labelled `24V_Out1` on
the silkscreen. That label is from the first plan, a 24 V supply for the solenoid
kicker. The solenoid later ran at 48 V from a stronger boost converter.

## Opening the sources

Each board folder is a KiCad project — open the `*.kicad_pro` (the matching
`.kicad_pcb` and `.kicad_sch` sit beside it). The loose `*.gbr` / `*.drl` /
`*.gbrjob` files are **generated** fabrication outputs; for ordering, prefer the
zipped packages in [`Fabrication/`](Fabrication). KiCad local-settings files
(`*.kicad_prl`) and auto-backups are intentionally git-ignored.

## Board checks

The [board checks](../../.github/workflows/boards.yml) run KiCad 10.0.4 on all five
boards on every push to `main` and every pull request: ERC on each schematic, and
DRC on each board including the comparison with its schematic. They also export
each board's schematic PDF, BOM, Gerbers with drill files, and 3D renders, which can
be downloaded from the run. Any ERC or DRC error fails the check. The same check on a
laptop with KiCad 10, from the repository root:

```
python tools/kicad_checks.py --export
```

In December 2026 DRC reported no errors on any board. ERC reported 11 errors, all
"input power pin not driven by any output power pin": 3 each on the Main, IR and
Line schematics and 2 on the Ultrasonic schematic (the Power schematic has none).
KiCad raises this when a power net is fed only from a connector or module pin;
a `PWR_FLAG` symbol on each of those nets clears it. Until that is done, the board
check fails. Both checks also report warnings (library and schematic-parity
differences, silkscreen overlaps); the run summary lists them by type.

## Licence

The board files in this folder are open hardware under the
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Source location:
<https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup>.

## Start with the wiring PDFs

If you only read one thing, read [`Wiring/`](Wiring): `Main_PCB.pdf`, `Power_PCB.pdf`,
`IR_PCB.pdf`, and `Line_PCB.pdf` list every connection (rails, sensor pins, UART
links) in plain language. They are the reference the firmware pin maps were verified
against.
