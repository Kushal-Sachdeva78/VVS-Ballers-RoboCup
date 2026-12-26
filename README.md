<p align="center">
  <img src="RoboCup%20Internationals%202025-26/Docs/Images/VVS_Ballers_Logo.jpeg" alt="VVS Ballers" width="220">
</p>

<h1 align="center">VVS Ballers: RoboCupJunior Soccer</h1>

<p align="center">
  Our robots for RoboCupJunior Soccer, season by season: from LEGO EV3 robots to the
  two robots we designed and built around the Teensy 4.1, which finished in the top 10 at
  RoboCup 2026 in Incheon.<br>
  Firmware (C++) · multi-board electronics (KiCad) · mechanical design (Fusion 360).<br>
  For RoboCupJunior teams building their own robots.
</p>

<p align="center">
  <a href="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/firmware.yml"><img src="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/firmware.yml/badge.svg?branch=main" alt="Firmware build"></a>
  <a href="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/boards.yml"><img src="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/boards.yml/badge.svg?branch=main" alt="Board checks"></a>
  <a href="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/tests.yml"><img src="https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/actions/workflows/tests.yml/badge.svg?branch=main" alt="Unit tests"></a>
</p>

<p align="center">
  <a href="https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/"><b>Documentation</b></a>:
  the boards, the firmware, a build guide and the test results
</p>

<p align="center">
  <img src="RoboCup%20Internationals%202025-26/Docs/Images/Robots/Both_Robots.jpg" alt="The two Internationals 2025-26 robots with the IR ball" width="760">
</p>

```bash
git clone https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup
```

---

## Results

| Season | Competition | Result |
|---|---|---|
| 2025-26 | RoboCup 2026, Incheon, South Korea (international), Soccer Infrared league | **Top 10** |
| 2025-26 | Nationals, India | **1st place** |
| 2025-26 | Regionals, India | Best Innovation Award |
| 2024-25 | RoboCup 2025, Salvador, Brazil (international) | Top 20 |
| 2024-25 | Nationals, India | 3rd place |
| 2024-25 | Regionals, India | 3rd place |
| 2023-24 | Nationals, India | Best Robot Design Award |
| 2023-24 | Regionals, India | Best Innovation Award |

At Incheon we played with two self-built robots, designed, wired, and programmed by a
team of two. The trophy and finals footage from the 2025-26 Nationals are in the
[Nationals gallery](RoboCup%20Nationals%202025-26/Gallery).

## Press and media

- [Two Students, Two Self-Built Robots, And A 9th-Place Finish At The Robot "World Cup"](https://www.republicworld.com/sports/two-students-two-self-built-robots-and-a-ninth-place-finish-at-the-robot-world-cup-2026-07-14-132303) (Republic World, July 2026)
- "Indian students secure a top-10 finish at RoboCup" (The Times of India, Delhi Times, 26 July 2026, page 9)
- [Team Instagram](https://www.instagram.com/vvs_ballers) - Robot builds, competition footage, and event coverage

<p align="center">
  <img src="RoboCup%20Internationals%202025-26/Docs/Images/Press/Delhi_Times_2026-07-26.webp" alt="Delhi Times, 26 July 2026, page 9: Indian students secure a top-10 finish at RoboCup" width="480">
</p>

---

## Seasons

| Season | What's inside |
|---|---|
| **[RoboCup Internationals 2025-26](RoboCup%20Internationals%202025-26/)** ⭐ *current* | Two autonomous Soccer-Infrared robots (attacker + defender): a Teensy 4.1 multi-board stack with an IR ball ring, line ring, ultrasonic, OpenMV goal camera, and 48 V solenoid kicker. Firmware + KiCad PCBs + Fusion CAD. |
| **[RoboCup Nationals 2025-26](RoboCup%20Nationals%202025-26/)** | Two robots: a fully custom attacker (Teensy 4.1 with our own IR ring board, at its first tournament) and an EV3 hybrid defender (EV3 brick running DC motors, HiTechnic IR seeker and compass, faster colour sensors, Arduino Nano kicker). The folder has the defender's EV3 program and kicker sketch, 3D-printed parts, the season poster, and the trophy and finals gallery. |
| **[RoboCup Regionals 2025-26](RoboCup%20Regionals%202025-26/)** | An EV3 robot with four omni wheels in a diamond, colour sensors underneath, IR distance sensors on both sides, an IR seeker and a compass, plus a separate Arduino kicker that fires when an ultrasonic sensor sees the ball. The folder has the EV3 program, the kicker sketch, the 3D-printed parts and the poster. |
| **[RoboCup 2024-25](RoboCup%202024-25/)** | The season before: the Team Description Paper, EV3 program and poster from RoboCup 2025 in Salvador, and the Nationals poster. |

> The **Internationals 2025-26** robots are the current flagship, and the rest of this
> page focuses on them. The full detail lives in that folder's
> **[detailed README](RoboCup%20Internationals%202025-26/README.md)** and a complete
> **[technical deep-dive](RoboCup%20Internationals%202025-26/Docs/HOW_IT_WORKS.md)**.
> Competition media: **[TDP](RoboCup%20Internationals%202025-26/Docs/TDP.md)** ·
> **[poster](RoboCup%20Internationals%202025-26/Docs/RoboCup_Internationals_Poster.png)** ·
> **[TDP video](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/releases/download/internationals-2025-26-media/VVS_Ballers_TDP_Video.mp4)** ·
> **[photo gallery](RoboCup%20Internationals%202025-26/Docs/Images)**.
>
> Code-span paths below (e.g. `Firmware/Attacker`) are relative to
> [`RoboCup Internationals 2025-26/`](RoboCup%20Internationals%202025-26/).

### Earlier-season highlights

- **Regionals 2025-26 (EV3):** four EV3 motors drove omni wheels set in a diamond.
  Colour sensors underneath kept the robot off the white lines and out of the goal
  area, IR distance sensors on the sides watched the walls, an IR seeker found the
  ball, and a compass kept the robot pointing the right way. A separate Arduino ran
  the kicker: when its ultrasonic sensor saw the ball, a gearmotor driven through a
  TB6612FNG swung forward, held and pulled back.
- **Nationals 2025-26 (two robots):** the attacker was fully custom, a Teensy 4.1
  with our own IR ring board, playing its first tournament. The defender was an EV3 hybrid:
  the EV3 brick ran DC motors, with a HiTechnic IR seeker and compass, faster colour
  sensors, and an Arduino Nano kicker (a relay-driven solenoid fired by an ultrasonic
  capture sensor). The EV3 brick has only four motor ports and its own colour sensors
  were slow to catch the line, hence the Nano kicker and the faster colour sensors; the
  defender stayed on the EV3 because our IR board was still in testing. The attacker's
  IR-ring code from Nationals is in
  [`RoboCup Nationals 2025-26/Code/Nationals_IR_Code`](RoboCup%20Nationals%202025-26/Code/Nationals_IR_Code).

---

## Internationals 2025-26: the robots at a glance

Both robots share one electronics stack and one chassis; only the role firmware on
the main board differs.

| | Attacker | Defender (goalkeeper) |
|---|---|---|
| Job | Win the ball, aim, and shoot the open corner | Hold the goal mouth and clear the ball |
| Main firmware | `Firmware/Attacker/Attacker_Chase_Aim_Kick_Line` | `Firmware/Defender/Defender_Full` |
| Ball | IR ring (16 sensors) | IR ring |
| Staying in bounds | **Line ring + ultrasonic fused** boundary escape | **Line** keeps it on the goal-area ("D") line; ultrasonic cross-check |
| Goal / aim | OpenMV camera to open-corner bearing | (camera optional) |
| Kicker | 48 V solenoid, camera-gated | Short clearing kick |

## Electronics: the boards

A **multi-board design**: each subsystem has its own microcontroller, and the boards
talk to the main board over compact **UART links** (CRC-8-framed, bar the plain-ASCII
IR link), keeping the fast sensor loops off the main control CPU.

| Board | MCU | Does | KiCad | Firmware |
|---|---|---|---|---|
| **Main** | Teensy 4.1 | Drive (4x DRV8263H), BNO055 IMU, capture sensor, kicker relay, all links | `PCB/Main` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Main_PCB_2.0.html)) | `Firmware/RobotMain` (built from `Firmware/Attacker` and `Firmware/Defender`) |
| **IR ring** | Teensy 4.1 | 16x TSSP58038 for ball bearing and distance | `PCB/IR` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/IR_PCB.html)) | `Firmware/IR_Ball_Sensor/Code2_Calibrated` |
| **Line ring** | Teensy 4.1 | 4x QTR-MD-05A (18 ch) for white-line detection | `PCB/Line` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Line_PCB.html)) | `Firmware/Line_Sensor/Line_PCB_Detect` |
| **Ultrasonic** | Arduino Nano Every | 4x HC-SR04 for wall distances | `PCB/Ultrasonic` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Ultrasonic_PCB.html)) | `Firmware/Ultrasonic` |
| **Camera** | OpenMV H7 | Goal / keeper / open-corner vision | - | `Firmware/Camera` |
| **Power** | - | 12 V / 5 V / 3.3 V rails + 48 V solenoid boost. The silkscreen label `24V_Out1` is from the first plan, a 24 V solenoid supply; the solenoid later ran at 48 V from a stronger boost converter. | `PCB/Power` ([schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_pcb) · [interactive BOM](https://kushal-sachdeva78.github.io/VVS-Ballers-RoboCup/ibom/Power_PCB.html)) | - |
| **Motor-current limiter** | Arduino Nano Every | Reads each DRV8263H's IPROPI current output and coasts that motor (DRVOFF) whenever it is above ~1 A | - | `Firmware/Motor_Current/Motor_Current_Limit_1A` |

The schematic and board links open each board's KiCad files from this repository
in [KiCanvas](https://kicanvas.org), a viewer that runs in the browser (nothing to
install). The interactive BOM links open each board's
[InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) page on
the documentation site: the parts list next to a drawing of the board that shows
where each part sits. The [Firmware README](RoboCup%20Internationals%202025-26/Firmware/README.md) marks
the sketch each board ran at RoboCup 2026. Human-readable wiring PDFs for the Main,
Power, IR, and Line boards are in
**[`PCB/Wiring/`](RoboCup%20Internationals%202025-26/PCB/Wiring)**.

## How it plays: design choices vs. the game

Everything is built around what actually wins (and loses) a RoboCupJunior Soccer
match. (A goal counts when the ball touches the **back wall of the goal**; touching a
wall or driving fully into the marked penalty area is an **out-of-bounds penalty**.)

- **Score in the goal.** The IR ring gives the ball's bearing; the main board chases
  it with an omni-wheel drive held straight by a BNO055 heading PID. Once the ball is
  captured, the OpenMV camera finds the goal, picks the **open corner** (dodging the
  keeper), and the chassis turns in place until that corner is dead ahead before the
  solenoid fires. Aiming for the open corner instead of the goal centre is how you
  beat a keeper.

- **Never cross the line (the expensive mistake).** The attacker treats a side as the
  field boundary **only when the line ring and the ultrasonics agree** (white line
  seen *and* wall within 300 mm), then flees away from it. Two independent sensors
  must concur, so one noisy reading can't make the robot dart out of bounds.

- **Keep the keeper on its line, not inside the box.** No robot may be *fully* inside
  the penalty area, so the defender uses the line ring to ride the **edge of the goal
  area ("the D")** while tracking the ball laterally and clearing it on contact.

- **Stay legal in the Infrared league.** IR-emitting rangefinders (ToF, LiDAR, IR
  distance sensors) are **banned** because they'd swamp other robots' IR ball
  sensors. That is why walls are ranged with **ultrasonic** HC-SR04s here, not IR.

- **Power within the rules.** The rules cap robot power at **48 V DC**; the solenoid
  kicker runs from a 48 V boost converter (right at the legal ceiling, for the hardest
  legal kick) while logic and motors run from 3.3 V / 5 V / 12 V rails.

- **Referee start/stop.** The main board pins out the RoboCupJunior **Communication
  Module** GO/STOP inputs, with firmware support toggled via `USE_COMMS` in the
  defender build.

The binary inter-board links (ultrasonic, line, camera to main) are short frames, each
guarded by an identical **CRC-8 (poly 0x07)**; the IR link is plain delimited ASCII.
Full byte-level layouts are in the
[technical deep-dive](RoboCup%20Internationals%202025-26/Docs/HOW_IT_WORKS.md).

## What we measured

<p align="center">
  <img src="RoboCup%20Internationals%202025-26/Docs/Images/Diagrams/Stall_Current_Graph.png" alt="Per-motor current during a 2 s stall: about 1.6 A with the limiter off, held between about 0.65 and 1.0 A with it on" width="720">
</p>

**Motor current at a stall.** The current in one motor over the first two seconds of a stalled wheel. Without the
limiter it settles near 1.6 A. With it, a Nano Every reads each driver's IPROPI current output and pulls DRVOFF at
1.0 A, so the current stays between about 0.65 and 1.0 A
([`Motor_Current_Limit_1A`](RoboCup%20Internationals%202025-26/Firmware/Motor_Current/Motor_Current_Limit_1A)).
Logged at 10 readings a second with an earlier version of the limiter.

<p align="center">
  <img src="RoboCup%20Internationals%202025-26/Docs/Images/Diagrams/Bearing_Error_Graph.png" alt="Mean bearing error against ball distance: the IR ring alone reaches about 19 degrees at 10 cm; fused with the camera it stays near 4 to 5 degrees" width="720">
</p>

**Ball bearing error against distance.** The mean bearing error of the IR ring alone and of the ring fused with the
camera, from 10 to 120 cm. The ring alone is worst with the ball close (about 19° at 10 cm); fused with the camera
the error stays near 4-5° across the whole range.
Logged at 10 readings a second with an earlier version of the code.

## Lessons and next version

- **What failed:** at a stall the motor drivers overheated, the ultrasonic board reset when the motors drew current,
  and the IR ring's bearing was unreliable with the ball close to the robot.
- **What we changed:** with our mentor's help, a separate Nano Every (Kushal's idea) now cuts any motor above about
  1 A, a bulk capacitor stopped the ultrasonic resets, and smoothing plus camera fusion fixed the IR ring at short range.
- **Next version:** wire the referee module's GO signal into `refereeGo()` so role switching resumes cleanly after a
  stoppage, move the current limiting onto the main board, and correct the Power board's `24V_Out1` label in its
  next revision.

## Team

| Member | Roles |
|---|---|
| **Kushal Sachdeva** (Team Leader) | Electronics, firmware and CAD |
| **Darsh Goel** | Mechanical: assembled both robots, set the sensor positions, helped design the omni wheels |
| **Aaryan Singhania** (until Nationals) | Base CAD for our Nationals robot, which the 2026 chassis starts from |

Region: **India** · League: **RoboCupJunior Soccer Infrared**

## Sponsors

Our thanks to **Amazon · DLF · Havells · OpenMV · Magnum Ventures · Budtree
Management**, and to our mentors, school, and the RoboCup Junior community for their
support.

## Related projects

- [K.A.D-Ballers-Genius-Olympiad](https://github.com/Kushal-Sachdeva78/K.A.D-Ballers-Genius-Olympiad): our mecanum-drive robot for the GENIUS Olympiad robotics competition
- More at [github.com/Kushal-Sachdeva78](https://github.com/Kushal-Sachdeva78)

## Licences

© 2026 VVS Ballers (Kushal Sachdeva, Darsh Goel). Three licences cover the three
kinds of work in this repository:

| What | Licence | Text |
|---|---|---|
| **Firmware and software:** the Arduino sketches (`.ino`, `.cpp`, `.h`), the OpenMV scripts (`.py`), the EV3 programs and the scripts in `tools/` | MIT | [`LICENSE`](LICENSE) |
| **Hardware:** the KiCad projects, Gerbers, drill files and fabrication zips, the wiring PDFs, and the Fusion 360, STEP, STL and 3MF files | CERN-OHL-S-2.0 | [`LICENSE-HARDWARE`](LICENSE-HARDWARE) |
| **Documentation:** the READMEs and other Markdown files, the Team Description Papers, posters, diagrams, slide deck and BOM, and the photos and videos | CC BY 4.0 | [`LICENSE-DOCS`](LICENSE-DOCS) |
| **Not covered: third-party part models.** The Pololu 20D gearmotor and gearmotor-bracket models in `Legacy/CAD/Old_Models/Motor_Bracket` (`.step` and `.stl`), and the part models in `PCB/3d-models` (also inside the board STEP exports and fabrication zips in `PCB/`): Teensy 4.1 (PJRC), BNO055 breakout `2472` (Adafruit), DRV8263H carrier and QTR-MD-05x (Pololu), Arduino Nano Every `ABX00028` (Arduino), `RF1-1A-DC-2-R-1` rocker switch (Switch Components), the RoboCupJunior Soccer communication module `modul_v3` (RoboCupJunior, Apache-2.0), and the `CW-019` relay module and HC-SR04 sensor (generic modules, maker not known). `PCB/3d-models/DC-DC_Module_43x20mm.step` is our own and is covered. The newspaper clipping in `Docs/Images/Press` is © The Times of India | Their owners' terms | - |

You're welcome to learn from and build on this work. When you share it, credit
"VVS Ballers (Kushal Sachdeva, Darsh Goel)" and link to this repository. Earlier
versions of the repository were released under the MIT License, and copies taken
from them keep that licence.
