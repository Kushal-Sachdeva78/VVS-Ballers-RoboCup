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

ERC reports no errors on any schematic, and DRC reports no errors on any board.
Each supply that feeds a power-input pin carries a `PWR_FLAG` where it comes in.
On the Power board that is only GND: its 12 V input and converter outputs reach
connector pins only. The schematics follow the boards as fabricated: every
footprint has a symbol with the same reference, value and footprint, and each net
holds the same pads. The `.kicad_pcb` files are left as fabricated (only their
title blocks were filled in), so two kinds of schematic-parity difference stay.
Each is excluded in the board's `.kicad_pro`:

- **Datasheet `~`.** The boards store KiCad's `~` placeholder for "no datasheet",
  and KiCad 10 reads the schematic's `~` as empty.
- **Net names on the Line and Ultrasonic boards.** Some parts were renamed on the
  board (`IC1` became `Teensy 4.1`, for example), and the board's net names still
  carry the old references. The pads on each net are the same.

KiCad ties an exclusion to a pad or footprint and the type of check, not to the
difference it found, so an exclusion covers that pad or footprint for any later
difference of the same type. So that a new difference cannot hide behind an old
exclusion, each exclusion's comment quotes, in KiCad's words, the difference that
was checked (`Checked: Field 'Datasheet' differs (PCB: '~', Schematic: ''). Why:
...`), and the board check fails if KiCad reports anything else for an excluded
pad or footprint.

Both checks also report warnings: library differences (footprints and symbols that
differ from, or are missing in, the KiCad libraries on the computer running the
check), silkscreen checks (overlaps, clearance to the board edge, text thickness),
the four `*_IPROPI` labels on Main that each reach only one pin on that board, and
on IR, Line and Main a `PWR_FLAG` on a net with Teensy 4.1 pins that the symbol
types as bidirectional. The run summary lists the warnings and the exclusions by
type.

### 3D models

The run summary also lists the 3D models KiCad cannot find. On a fresh clone they
are:

- **20 footprints whose part models were on the design computer**, behind a path
  variable `${X}` that this repository does not define or an absolute path on that
  computer: the Teensy 4.1 on IR, Line and Main; on Main the BNO055 breakout
  (`2472`), the four DRV8263H carriers, `CW-019` and J6's `hub_board` and
  `modul_v3`; the `RF1-1A-DC-2-R-1` switch on Power; the four QTR-MD-05x sensor
  boards on Line; and the four HC-SR04 sensors and the Nano Every (`ABX00028`) on
  Ultrasonic. These parts are missing from renders made from a fresh clone: only
  their pads, silkscreen and any pin-header models show.
- **The six Power terminal blocks** also name a MaiXu MX126 model that KiCad does
  not ship. They render the Phoenix MKDS-1,5-2 model that each one lists as well.

The Power board's three DC-DC converter modules (step-up, 5 V and 3.3 V
step-down) have no model of their own: only their pin headers are modelled.

## Licence

The board files in this folder are open hardware under the
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Source location:
<https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup>.

Not covered: the third-party part models inside the board STEP exports
(`*/*.step`, and `Line/Line_PCB.stl`, which is a STEP export too) and inside the
fabrication zips: Teensy 4.1, BNO055 breakout (`2472`), Pololu DRV8263H carrier,
Pololu QTR-MD-05x, `CW-019`, `modul_v3`, `RF1-1A-DC-2-R-1`, HC-SR04 and Arduino
Nano Every (`ABX00028`). They remain their owners' work under their owners' terms.

## Start with the wiring PDFs

If you only read one thing, read [`Wiring/`](Wiring): `Main_PCB.pdf`, `Power_PCB.pdf`,
`IR_PCB.pdf`, and `Line_PCB.pdf` list every connection (rails, sensor pins, UART
links) in plain language. They are the reference the firmware pin maps were verified
against.
