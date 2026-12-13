# PCB

KiCad sources, Gerbers, drill and job files for every board, plus human-readable
wiring and ready-to-order fab packages.

| Folder | Board | Contents | View in the browser |
|---|---|---|---|
| `Main/` | Main board (Teensy 4.1 carrier) | KiCad source + Gerbers — drivers, IMU, links, kicker relay (Main_PCB 2.0) | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Main_PCB_2.0.html) |
| `IR/` | IR ball ring | 16× TSSP58038 + Teensy | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/IR_PCB.html) |
| `Line/` | Line ring | 4× QTR-MD-05A + Teensy | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Line_PCB.html) |
| `Ultrasonic/` | Ultrasonic board | 4× HC-SR04 + Nano Every | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Ultrasonic_PCB.html) |
| `Power/` | Power board | 12 V / 5 V / 3.3 V rails + 48 V solenoid boost (see the note on `24V_Out1` below) | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Power_PCB.html) |
| `Wiring/` | — | **wiring PDFs** for the Main, Power, IR and Line boards (the netlist in plain language) | — |
| `Fabrication/` | — | ready-to-order Gerber **zips** | — |
| `3d-models/` | — | 3D models of the boards' parts (see [3D models](#3d-models)) | — |

The previous main board revision is archived in
[`../Legacy/PCB/Main_v1`](../Legacy/PCB/Main_v1) ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Legacy/PCB/Main_v1/Main_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Legacy/PCB/Main_v1/Main_PCB.kicad_pcb)).

The schematic and board links open the KiCad files from this repository in
[KiCanvas](https://kicanvas.org), a viewer that runs in the browser (nothing to
install). The interactive BOM links open each board's
[InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) page on
the documentation site: the parts list next to a drawing of the board that shows
where each part sits.

The IR, Line, Power and Ultrasonic boards were each fabricated once, so their title blocks carry revision 1.0; their fabrication job files record no revision.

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
each board's schematic PDF, BOM, Gerbers with drill files and 3D renders, and make
an interactive BOM of each board with InteractiveHtmlBom 2.12.0; all of them can be
downloaded from the run. Any ERC or DRC error fails the check. The same check on a
laptop with KiCad 10, from the repository root:

```
python tools/kicad_checks.py --export
```

To make an interactive BOM on a laptop, run InteractiveHtmlBom's own script with a
Python that has KiCad's `pcbnew` module: the Python that comes with KiCad (on Linux,
the system `python3`). For the Power board, from the repository root in a POSIX
shell (Git Bash on Windows):

```
python -m pip install --no-deps --target kicad-out/ibom-tool InteractiveHtmlBom==2.12.0
KICAD_PYTHON="C:/Program Files/KiCad/10.0/bin/python.exe"    # on Linux: python3
"$KICAD_PYTHON" kicad-out/ibom-tool/InteractiveHtmlBom/generate_interactive_bom.py \
  --no-browser --dest-dir "$PWD/kicad-out/ibom" --name-format %f \
  --include-tracks --include-nets "RoboCup Internationals 2025-26/PCB/Power/Power_PCB.kicad_pcb"
```

`--no-deps` leaves out wxPython and jsonschema, which InteractiveHtmlBom needs only
for its settings window and for its JSON input, and `--dest-dir` is a full path
because InteractiveHtmlBom reads a relative one from the board's own folder.

ERC reports no errors on any schematic, and DRC reports no errors on any board.
Each supply that feeds a power-input pin carries a `PWR_FLAG` where it comes in.
On the Power board that is only GND: its 12 V input and converter outputs reach
connector pins only. The schematics follow the boards as fabricated: every
footprint has a symbol with the same reference, value and footprint, and each net
holds the same pads. The `.kicad_pcb` files are left as fabricated (only their
title blocks and 3D-model references were changed), so two kinds of schematic-parity
difference stay.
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

Every part on the five boards has a 3D model, so KiCad's 3D viewer and the renders
from the board checks show each board complete; the run summary lists any model
KiCad cannot find. The models that KiCad's own library does not have are in
[`3d-models/`](3d-models), and the footprints point at them as
`${KIPRJMOD}/../3d-models/<file>`, with the offsets and rotations they were placed with:

| File | Part | Part made by | Board |
|---|---|---|---|
| `Teensy 4.1--3DModel-STEP-269445.STEP` | Teensy 4.1 | PJRC | Main, IR, Line |
| `2472.STEP` | BNO055 breakout, product 2472 | Adafruit | Main |
| `drv8263h-single-brushed-dc-motor-carrier.step` | DRV8263H motor driver carrier | Pololu | Main |
| `CW-019.stp` | CW-019 relay module, the kicker relay | — (generic module) | Main |
| `modul_v3.step` | RoboCupJunior Soccer communication module | RoboCupJunior, which publishes its files in [soccer-communication-module](https://github.com/robocup-junior/soccer-communication-module) under Apache-2.0; its licence text is in [`modul_v3.LICENSE.txt`](3d-models/modul_v3.LICENSE.txt) | Main |
| `qtr-md-05x.step` | QTR-MD-05A reflectance sensor array | Pololu | Line |
| `RF1-1A-DC-2-R-1--3DModel-STEP-510211.STEP` | RF1-1A-DC-2-R-1 rocker switch | Switch Components | Power |
| `HC-SR04.step` | HC-SR04 ultrasonic sensor | — (generic module) | Ultrasonic |
| `ABX00028.step` | Arduino Nano Every (ABX00028) | Arduino | Ultrasonic |
| `DC-DC_Module_43x20mm.step` | the three DC-DC converter modules; our own simplified model | — | Power |

The third-party models are the ones the boards were designed with, split out of
the board STEP exports in each board's folder with their geometry unchanged, by
[`tools/step_extract.py`](../../tools/step_extract.py) (usage in its docstring), so they can be made again from the repository. They
are kept in git itself rather than in Git LFS
([`3d-models/.gitattributes`](3d-models/.gitattributes)), so a clone without Git
LFS, like the one the board checks use, renders every part.

`modul_v3.step` is passed on under the Apache License 2.0, as the licence asks, with its
unmodified text next to the model in [`3d-models/modul_v3.LICENSE.txt`](3d-models/modul_v3.LICENSE.txt).
The upstream repository has no NOTICE file.

- **IR ring receivers.** The 16 TSSP58038 receivers use KiCad's own model of the
  Vishay Minicast package (`OptoDevice.3dshapes/Vishay_MINICAST-3Pin.step`), the
  package the [TSSP58038 datasheet](https://www.vishay.com/docs/82479/tssp580.pdf)
  gives (5.0 x 6.95 x 4.8 mm). The receivers are fitted from the underside of the
  ring with the lens facing outwards, as on the robot, so the model hangs below the
  board.
- **DC-DC converter modules.** The step-up module and the 5 V and 3.3 V step-down modules share one simplified model,
  written by [`tools/make_dcdc_model.py`](../../tools/make_dcdc_model.py): a module
  board with the outline and pin positions marked on the Power board's silkscreen
  (43 x 20 mm, pins 39 x 16 mm apart), resting on the pin headers' plastic, with a
  TO-263-5 regulator, the five-lead package in the
  [photos of the built board](../Docs/Images/Electronics/Power_PCB_Assembled.jpg),
  and an inductor. The inductor's size and where the regulator and inductor sit on
  the module are approximate, from those photos, and the modules' trimmers,
  capacitors and diodes are left out.
- **Removed:** the model entries that pointed at files this repository does not
  have: J6's `hub_board` and a hidden relay-module model on Main, and the MaiXu
  MX126 models named by the Power terminal blocks, which KiCad does not ship. The
  terminal blocks keep their Phoenix MKDS-1,5-2 model.

## Licence

The board files in this folder are open hardware under the
[CERN-OHL-S-2.0](../../LICENSE-HARDWARE). Source location:
<https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup>.

Not covered: the third-party part models in [`3d-models/`](3d-models), which are
also inside the board STEP exports (`*/*.step`, and `Line/Line_PCB.stl`, which is a
STEP export too) and the fabrication zips: Teensy 4.1 (PJRC), BNO055 breakout
`2472` (Adafruit), DRV8263H carrier and QTR-MD-05x (Pololu), Arduino Nano Every
`ABX00028` (Arduino), `RF1-1A-DC-2-R-1` rocker switch (Switch Components), the
RoboCupJunior Soccer communication module `modul_v3` (RoboCupJunior, Apache-2.0, licence text in `3d-models/modul_v3.LICENSE.txt`),
and the `CW-019` relay module and HC-SR04 sensor (generic modules, maker not
known). They remain their owners' work under their owners' terms.
`3d-models/DC-DC_Module_43x20mm.step` is our own and is covered.

## Start with the wiring PDFs

If you only read one thing, read [`Wiring/`](Wiring): `Main_PCB.pdf`, `Power_PCB.pdf`,
`IR_PCB.pdf`, and `Line_PCB.pdf` list every connection (rails, sensor pins, UART
links) in plain language. They are the reference the firmware pin maps were verified
against.
