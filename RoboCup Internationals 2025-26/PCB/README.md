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
Each supply that comes in through a connector carries a `PWR_FLAG`, so ERC knows
the net is driven. The schematics follow the boards as fabricated: every footprint
has a symbol with the same reference, value and footprint, and each net holds the
same pads. The `.kicad_pcb` files are left as fabricated (only their title blocks
were filled in), so two kinds of schematic-parity difference stay. Each is excluded
in the board's `.kicad_pro`, with a comment saying why:

- **Datasheet `~`.** The boards store KiCad's `~` placeholder for "no datasheet",
  and KiCad 10 reads the schematic's `~` as empty.
- **Net names on the Line and Ultrasonic boards.** Some parts were renamed on the
  board (`IC1` became `Teensy 4.1`, for example), and the board's net names still
  carry the old references. The pads on each net are the same.

Both checks also report warnings: library differences (footprints and symbols that
differ from, or are missing in, the KiCad libraries on the computer running the
check), silkscreen checks (overlaps, clearance to the board edge, text thickness),
the four `*_IPROPI` labels on Main that each reach only one pin on that board, and
on IR, Line and Main a `PWR_FLAG` on a net with Teensy 4.1 pins that the symbol
types as bidirectional. The run summary lists the warnings and the exclusions by
type.

## Licence

The board files in this folder are open hardware under the
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Source location:
<https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup>.

## Start with the wiring PDFs

If you only read one thing, read [`Wiring/`](Wiring): `Main_PCB.pdf`, `Power_PCB.pdf`,
`IR_PCB.pdf`, and `Line_PCB.pdf` list every connection (rails, sensor pins, UART
links) in plain language. They are the reference the firmware pin maps were verified
against.
