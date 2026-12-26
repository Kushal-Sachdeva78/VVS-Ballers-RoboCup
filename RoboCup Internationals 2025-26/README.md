<p align="center">
  <img src="Docs/Images/VVS_Ballers_Logo.jpeg" alt="VVS Ballers" width="220">
</p>

<h1 align="center">VVS Ballers: RoboCupJunior Soccer (Internationals 2025-26)</h1>

<p align="center">
  Two fully autonomous robots, an <b>attacker</b> and a <b>defender</b>, for the
  <b>RoboCupJunior Soccer Infrared</b> (formerly Lightweight) league.<br>
  Firmware(C++) · multi-board electronics (KiCad) · mechanical design (Fusion 360).
</p>

<p align="center">
  <img src="Docs/Images/Robots/Both_Robots.jpg" alt="The two robots (one white, one green) facing off over the IR ball" width="760">
</p>

---

## About

This folder is the **Internationals 2025-26** season of the VVS Ballers
RoboCupJunior Soccer robots: the firmware that runs them, the PCBs that make up
their electronics, and the CAD for their chassis. The robots chase an infrared-emitting ball, kick with a
solenoid, and stay inside the field using a line-sensor ring backed up by ultrasonic
ranging. The attacker finds the goal with a camera.

In **RoboCupJunior Soccer**, two teams of two robots play autonomous soccer on a
green field with white boundary lines. A goal is scored when the ball touches the
**back wall of the goal**; touching a wall or driving fully into the marked
penalty area is an **out-of-bounds penalty**. Every design decision here
is made against those facts: score in the goal, never cross the line, stay legal.
(See [How the robot works](Docs/HOW_IT_WORKS.md) for the full technical write-up.)

> **2026 ball note:** the Soccer Infrared league switched to the new 42 mm
> open-source [IR golf ball](https://github.com/robocup-junior/ir-golf-ball), the
> same size as the Vision-league golf ball. The IR ring firmware here is tuned for it.

## Competition documents & media

| | |
|---|---|
| 📄 **Team Description Paper** | [`Docs/TDP.md`](Docs/TDP.md) |
| 🎬 **TDP video** | [Watch / download](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/releases/download/internationals-2025-26-media/VVS_Ballers_TDP_Video.mp4) (154 MB, hosted under [Releases](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/releases)) |
| 🖼️ **Poster** | [`Docs/RoboCup_Internationals_Poster.png`](Docs/RoboCup_Internationals_Poster.png) |
| 🎤 **Group-interview deck** | [`Docs/VVS_Ballers_GroupInterview_Deck.pptx`](Docs/VVS_Ballers_GroupInterview_Deck.pptx) |
| 📊 **Block diagram & BOM** | [`Docs/VVS_Ballers_Electronics_Block_Diagram.png`](Docs/VVS_Ballers_Electronics_Block_Diagram.png) · [`Docs/VVS_Ballers_BOM.csv`](Docs/VVS_Ballers_BOM.csv) (table) · [`Docs/VVS_Ballers_BOM.xlsx`](Docs/VVS_Ballers_BOM.xlsx) |
| 📷 **Photo gallery** | [`Docs/Images/`](Docs/Images): robots · electronics · mechanical · diagrams · team |

<p align="center">
  <a href="Docs/RoboCup_Internationals_Poster.png"><img src="Docs/RoboCup_Internationals_Poster.png" alt="RoboCup Internationals 2025-26 poster" width="340"></a>
</p>

## Team

| Member | Roles |
|---|---|
| **Kushal Sachdeva** (Team Leader) | Electronics, firmware and CAD |
| **Darsh Goel** | Mechanical: assembled both robots, set the sensor positions, helped design the omni wheels |
| **Aaryan Singhania** (until Nationals) | Base CAD for our Nationals robot, which the 2026 chassis starts from |

Region: **India** · League: **RoboCupJunior Soccer Infrared**

<p align="center">
  <img src="Docs/Images/Team/Team_Photo.jpg" alt="Team VVS Ballers" width="520">
</p>

## The robots at a glance

Both robots share one electronics stack, one chassis and the same firmware; only the
attacker carries the camera.

| | Attacker | Defender (goalkeeper) |
|---|---|---|
| Job | Win the ball, aim, and shoot the open corner | Hold the goal mouth and clear the ball |
| Main firmware | `Firmware/RobotMain` (attacker role) | `Firmware/RobotMain` (keeper role) |
| Ball | IR ring (16 sensors) | IR ring |
| Staying in bounds | **Line ring + ultrasonic fused** boundary escape | **Line** keeps it on the goal-area ("D") line; ultrasonic cross-check |
| Goal / aim | OpenMV camera → open-corner bearing | No camera |
| Kicker | 48 V solenoid, camera-gated | Short clearing kick |

## Electronics: the boards

The robot is a **multi-board design**: each subsystem has its own microcontroller,
and the boards talk to the main board over compact **UART links** (CRC-8-framed, bar
the plain-ASCII IR link). This keeps
the fast sensor loops off the main control CPU.

| Board | MCU | Does | KiCad | Firmware |
|---|---|---|---|---|
| **Main** | Teensy 4.1 | Drive (4× DRV8263H), BNO055 IMU, capture sensor, kicker relay, all links | `PCB/Main` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Main_PCB_2.0.html)) | `Firmware/RobotMain` (built from `Firmware/Attacker` and `Firmware/Defender`) |
| **IR ring** | Teensy 4.1 | 16× TSSP58038 → ball bearing & distance | `PCB/IR` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/IR_PCB.html)) | `Firmware/IR_Ball_Sensor/Code2_Calibrated` |
| **Line ring** | Teensy 4.1 | 4× QTR-MD-05A (18 ch) → white-line detection | `PCB/Line` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Line_PCB.html)) | `Firmware/Line_Sensor/Line_PCB_Detect` |
| **Ultrasonic** | Arduino Nano Every | 4× HC-SR04 → wall distances | `PCB/Ultrasonic` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Ultrasonic_PCB.html)) | `Firmware/Ultrasonic` |
| **Camera** | OpenMV H7 | Goal / keeper / open-corner vision | - | `Firmware/Camera` |
| **Power** | - | 12 V / 5 V / 3.3 V rails + 48 V solenoid boost. The silkscreen label `24V_Out1` is from the first plan, a 24 V solenoid supply; the solenoid later ran at 48 V from a stronger boost converter. | `PCB/Power` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Power_PCB.html)) | - |
| **Motor-current limiter** | Arduino Nano Every | Reads each DRV8263H's IPROPI current output and coasts that motor (DRVOFF) whenever it is above ~1 A | - | `Firmware/Motor_Current/Motor_Current_Limit_1A` |

The schematic and board links open each board's KiCad files from this repository in
[KiCanvas](https://kicanvas.org), a viewer that runs in the browser (nothing to
install). The interactive BOM links open each board's
[InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) page on
the documentation site: the parts list next to a drawing of the board that shows
where each part sits. Wiring PDFs for the Main, Power, IR and Line boards are in
**[`PCB/Wiring/`](PCB/Wiring)**, and the wiring is explained in
[How the robot works](Docs/HOW_IT_WORKS.md). A whole-robot
[electronics block diagram](Docs/VVS_Ballers_Electronics_Block_Diagram.png) and the
full [bill of materials](Docs/VVS_Ballers_BOM.csv) live in `Docs/`. The BOM lists
part numbers, quantities per robot and for both robots, unit costs and a total per
robot, in EUR. A part number is the maker's or seller's number from the buying link,
or the part's own name where that is a part number; `—` marks a part with none.
The five PCB prices are from the JLCPCB invoice; the other prices are researched
market estimates, not what the team paid. The `.csv` is generated from
[`VVS_Ballers_BOM.xlsx`](Docs/VVS_Ballers_BOM.xlsx) by `tools/bom_to_csv.py`, and
the firmware build check fails if it is out of date.

<p align="center">
  <img src="Docs/Images/Electronics/Main_PCB_2.0.png" alt="Main PCB 2.0" width="19%">
  <img src="Docs/Images/Electronics/IR_PCB.png" alt="IR ring PCB" width="19%">
  <img src="Docs/Images/Electronics/Line_PCB.png" alt="Line ring PCB" width="19%">
  <img src="Docs/Images/Electronics/Power_PCB.png" alt="Power PCB" width="19%">
  <img src="Docs/Images/Electronics/Ultrasonic_PCB.png" alt="Ultrasonic PCB" width="19%">
</p>
<p align="center"><i>The five boards: Main 2.0 · IR ring · Line ring · Power · Ultrasonic
(KiCad renders; build photos in <a href="Docs/Images/Electronics">Docs/Images/Electronics</a>)</i></p>

## How it plays: design choices vs. the game

Everything here is built around what actually wins (and loses) a RoboCupJunior
Soccer match:

- **Score in the goal.** The IR ring gives the ball's bearing; the main board chases
  it with an omni-wheel drive held straight by a BNO055 heading PID. Once the ball
  is captured, the OpenMV camera finds the goal, picks the **open corner** (dodging
  the keeper), and the chassis turns in place until that corner is dead ahead before
  the solenoid fires. Aiming the open corner instead of the goal centre is how you
  beat a keeper.

- **Never cross the line (the expensive mistake).** Touching a wall *or* driving
  fully into the marked penalty area is an **out-of-bounds penalty**; the robot is
  removed for a minute, and any goal scored while it's penalised is wiped. The
  attacker therefore treats a side as the field boundary **only when the line ring
  and the ultrasonics agree** (white line seen *and* wall within 300 mm), then flees
  away from it. Two independent sensors must concur, so one noisy reading can't make
  the robot dart out of bounds.

- **Keep the keeper on its line, not inside the box.** No robot may be *fully* inside
  the penalty area (that's out of bounds), so the defender uses the line ring to ride
  the **edge of the goal area ("the D")**, staying on the line rather than crossing
  it, while tracking the ball laterally and clearing it on contact.

- **Stay legal in the Infrared league.** IR-emitting rangefinders (ToF, LiDAR, IR
  distance sensors) are **banned** in the Infrared league because they'd swamp other
  robots' IR ball sensors, which is exactly why walls are ranged with **ultrasonic**
  HC-SR04s here, not IR. The reflectance line sensors face **down at the floor** and
  are shrouded so their light can't be mistaken for the orange ball by other teams'
  cameras.

- **Power within the rules.** The rules cap robot power at **48 V DC**; the solenoid
  kicker runs from a 48 V boost converter, right at the legal ceiling for the
  hardest legal kick, while logic and motors run from 3.3 V / 5 V / 12 V rails.

- **Referee start/stop.** The main board reads the RoboCupJunior **Communication
  Module** GO/STOP lines, so a referee can start and halt the robot as the rules
  require at the international competition.

## Folder structure

```
RoboCup Internationals 2025-26/
├─ README.md                  ← you are here
├─ Docs/
│  ├─ HOW_IT_WORKS.md         ← full technical deep-dive
│  ├─ MAPPING.md              ← original → new file/folder mapping
│  ├─ TDP.md                  ← Team Description Paper (Markdown)
│  ├─ TDP_images/             ← images embedded in TDP.md
│  ├─ RoboCup_Internationals_Poster.png
│  ├─ VVS_Ballers_GroupInterview_Deck.pptx
│  ├─ VVS_Ballers_BOM.xlsx    ← bill of materials (source)
│  ├─ VVS_Ballers_BOM.csv     ← the same BOM as a table, with totals
│  ├─ VVS_Ballers_Electronics_Block_Diagram.png
│  └─ Images/                 ← gallery: Robots · Electronics · Mechanical · Diagrams · Team
├─ Firmware/                  ← all microcontroller code
│  ├─ RobotMain/              ← main-board firmware that ran at Incheon (either role, via RobotLink)
│  ├─ Comms/                  ← RobotLink: 2.4 GHz role switching (master copy)
│  ├─ Attacker/               ← attacker role source (Attacker_Chase_Aim_Kick_Line)
│  ├─ Defender/               ← keeper role source (Defender_Full)
│  ├─ IR_Ball_Sensor/         ← IR ring (Code2_Calibrated ran at Incheon) + calibration tool
│  ├─ Line_Sensor/            ← QTR line ring (Line_PCB_Detect ran at Incheon) + raw reader
│  ├─ Ultrasonic/             ← Nano Every HC-SR04 board (ran at Incheon) + main-board parser
│  ├─ Camera/                 ← OpenMV H7 goal vision (Goal_Cam.py ran at Incheon)
│  ├─ Motor_Current/          ← 1 A motor-current limiter (Nano Every, ran at Incheon)
│  └─ README.md
├─ PCB/                       ← KiCad sources, Gerbers, wiring PDFs, fab zips
│  ├─ Main/ IR/ Line/ Ultrasonic/ Power/
│  ├─ Wiring/        ← human-readable wiring PDFs (Main, Power, IR, Line)
│  ├─ Fabrication/   ← ready-to-order Gerber zips
│  ├─ 3d-models/     ← 3D models of the boards' parts
│  └─ README.md
├─ CAD/                       ← Fusion 360 sources + printable STLs
│  ├─ Fusion/   Printable/{Chassis, Drive, Ball_Capture, Sensor_Mounts}
│  └─ README.md
└─ Legacy/                    ← superseded designs, kept for history (see Legacy/README.md)
```

## Build & flash

All boards build in the **Arduino IDE** (each sketch folder is named to match its
`.ino`), with Teensyduino for the Teensy 4.1 boards, or with **arduino-cli**. The
exact core and library versions they build with are listed in
[`Firmware/README.md`](Firmware/README.md#builds-with).

| Target | Board setting | Libraries / notes |
|---|---|---|
| Main board (attacker/defender) | Teensy 4.1, USB Type *Serial* | Adafruit BNO055 + Adafruit Unified Sensor (Defender OLED option also needs SSD1306 + GFX) |
| IR ring | Teensy 4.1 | none (core `analogRead`); flash `Code2_Calibrated` |
| Line ring | Teensy 4.1 | none; flash `Line_PCB_Detect` |
| Ultrasonic | Arduino Nano Every (megaAVR) | none; *Registers emulation → None (ATMEGA4809)* |
| Motor-current limiter | Arduino Nano Every | none; flash `Motor_Current_Limit_1A` |
| Camera | OpenMV H7 | save `Goal_Cam.py` to the H7 flash as `main.py` |

## Inter-board links (summary)

Three of the four links are short binary frames with a 2-byte sync and an identical
**CRC-8 (poly 0x07)**, so the main board can reject any corrupted frame; the IR link
is plain delimited ASCII:

- **IR → Main** (Serial4): ASCII `"<dir>a … <dist>b"`, `500` = no ball (no checksum).
- **Ultrasonic → Main** (Serial3): 13-byte frame, four `uint16` mm distances + status.
- **Line → Main** (Serial8): 9-byte frame, per-side white-line bitmask + counts.
- **Camera → Main** (Serial2): 11-byte frame, goal/keeper/ball flags + bearings,
  open-corner angle, and the orange-ball bearing/distance (camera+IR fusion).

Full byte-level layouts are in [How the robot works](Docs/HOW_IT_WORKS.md).

## Sponsors

Our thanks to **Amazon · DLF · Havells · OpenMV · Magnum Ventures · Budtree
Management** for supporting the team.

## Licences

© 2026 VVS Ballers (Kushal Sachdeva, Darsh Goel). The firmware is under the MIT
License, the hardware (KiCad, CAD and print files) under the CERN-OHL-S-2.0, and the
documentation, photos and videos under CC BY 4.0. The
[Licences section of the main README](../README.md#licences) says which covers what.
