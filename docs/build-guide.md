# Build guide

Everything needed to build a pair of robots: the parts and what they cost, the
boards, the printed parts, how the stack goes together, and how to flash each board.

## Bill of materials

Quantities are per robot; the line totals are for both robots. Prices are in EUR.

<!-- bom-table -->

- **Where the prices come from.** The five PCB prices are from the team's JLCPCB
  invoice (a minimum order of five of each board; the boards beyond the two in the
  robots are spares). Every other price is a researched market estimate, not what
  the team paid. The team description paper puts the components in each robot at
  about 600 euro.
- **Part numbers.** A part number is the maker's or seller's number from the buying
  link, or the part's own name where that is a part number; `—` marks a part with
  none. The custom boards are listed under their KiCad project names.
- **Files.** The bill of materials is kept in
  [`VVS_Ballers_BOM.xlsx`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Docs/VVS_Ballers_BOM.xlsx);
  [`tools/bom_to_csv.py`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/tools/bom_to_csv.py)
  turns it into
  [`VVS_Ballers_BOM.csv`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Docs/VVS_Ballers_BOM.csv),
  which GitHub shows as a table and which this page is built from
  ([download the CSV](media/VVS_Ballers_BOM.csv)). The firmware build check fails if
  the CSV is out of date.

## Boards

The five boards were made by JLCPCB. Each board folder in
[`PCB/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB)
holds the KiCad project with the Gerber and drill files exported from it, and
[`PCB/Fabrication`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Fabrication)
holds the zipped packages for ordering. The
[board checks](test-results.md#automated-checks) also export each board's Gerbers
with drill files on every run.

Each board has its own page with its schematic, interactive BOM, photos and a
bring-up checklist: [Main](boards/main.md) · [IR ring](boards/ir.md) ·
[Line ring](boards/line.md) · [Power](boards/power.md) ·
[Ultrasonic](boards/ultrasonic.md). Bring up the Power board first, on its own.

## Printed parts

The chassis was designed in Fusion 360. The sources are in
[`CAD/Fusion`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/CAD/Fusion)
(`Main_Robot.f3z` is the whole robot) and the print files in
[`CAD/Printable`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/CAD/Printable),
grouped by subsystem:

| Folder | What it prints |
|---|---|
| `Chassis/` | side walls, base and top base, support beams, lifting handle |
| `Drive/` | omni wheels, rollers, couplings |
| `Ball_Capture/` | the capture mouth (every iteration) |
| `Sensor_Mounts/` | IR cover, camera holders, ultrasonic holders and plates |

The parts were printed on a Bambu Lab printer in PETG, with TPU where grip matters.
The CAD files are stored with Git LFS: run `git lfs install` once before cloning.
The whole robot fits the league's limits of 22 cm and 1.5 kg; the capture mouth
holds the ball within the rules' 1.5 cm capture zone, and the handle gives the
clearance the rules ask for when a robot is lifted.

## Assembly

The robot is built as a stack, from the drive base at the bottom to the ultrasonic
ring and the camera at the top. The steps follow the robots as built.

1. **Omni wheels.** Each wheel is a printed PETG hub with TPU rollers round its rim.
   The wheels were refined over three print rounds for roller diameter, count, grip
   and concentricity. Build four per robot.

    ![A printed hub before its rollers are fitted, and a finished wheel](media/Mechanical/3D_Printed_Omni_Wheel_Opened.jpg){ width="70%" }

2. **Drive base.** Mount the four Pololu 20D 12 V gearmotors in the base, one per
   wheel, in a diamond, and fit each wheel to its motor through a coupling.

    ![An omni wheel in its pocket in the base](media/Mechanical/3D_Printed_Omni_Wheel.jpg){ width="70%" }

3. **Line ring.** Fix the plus-shaped line ring under the base with the four
   reflectance arrays facing the floor: QTR1 to the right, QTR2 to the front, QTR3
   to the left and QTR4 to the back.

    ![Robot 2 from below, with the line ring under the base](media/Robots/Robot_2_Bottom_View.jpg){ width="70%" }

4. **Main and Power boards.** Fit the main board, with its four motor-driver
   carriers, the BNO055, the relay and the Nano Every current limiter, and the Power
   board above the motors.

5. **IR ring.** Fit the IR ring above the main board, under the printed IR cover,
   whose holes were reamed to 3.2 mm. The ring has to stay rigid and level through
   collisions.

6. **Ultrasonic board and camera.** The ultrasonic board goes on top in its printed
   holder, one HC-SR04 facing each side. Where a camera is fitted, the OpenMV H7 sits
   in its holder at the top, facing forward (Robot 1 below).

    ![Robot 1 from the front](media/Robots/Robot_1_Front_View.jpg){ width="70%" }

7. **Kicker.** The solenoid sits in the capture mouth at the front: a printed mount
   and coupling line its plunger up with the centre of the ball, and the capture
   HC-SR04 looks into the mouth. The relay on the main board switches it from the
   48 V rail.

8. **Handle and debug door.** Fit the lifting handle on top. A printed flap in the
   base's side wall opens onto the motors and the wiring inside, so they can be
   checked without taking the robot apart.

    ![The debug door open on the side of the base](media/Mechanical/Debug_Door_Flap.jpg){ width="70%" }

9. **Wiring.** Connect the rails and the links as the board pages and the
   [wiring PDFs](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Wiring)
   show, one board at a time, working through each bring-up checklist.

## Flashing

All the Arduino sketches build in the Arduino IDE (each sketch folder is named after
its `.ino`), with Teensyduino for the Teensy 4.1 boards, or with arduino-cli.

| Target | Board setting | Flash | Libraries and notes |
|---|---|---|---|
| Main board, both robots | Teensy 4.1, USB Type *Serial* (`teensy:avr:teensy41`) | `RobotMain` | Adafruit BNO055, Adafruit Unified Sensor and Adafruit BusIO; RF24 (TMRh20). SSD1306 and GFX only if the defender's OLED option is turned on |
| IR ring | Teensy 4.1 | `Code2_Calibrated` | none (core `analogRead`) |
| Line ring | Teensy 4.1 | `Line_PCB_Detect` | none |
| Ultrasonic board | Arduino Nano Every, *Registers emulation: None (ATMEGA4809)* (`arduino:megaavr:nona4809:mode=off`) | `Ultrasonic_NanoEvery` | none |
| Motor-current limiter | Arduino Nano Every, as above | `Motor_Current_Limit_1A` | none |
| Camera | OpenMV H7 | `Goal_Cam.py`, saved to the camera's flash as `main.py` | see below |

Every sketch is known to build with these versions; the firmware build check
installs exactly these:

| Tool or library | Version |
|---|---|
| arduino-cli | 1.5.1 |
| Teensy core `teensy:avr` (Teensyduino) | 1.62.0 |
| Arduino megaAVR core `arduino:megaavr` | 1.8.8 |
| Adafruit BNO055 | 1.6.4 |
| Adafruit Unified Sensor | 1.1.15 |
| Adafruit BusIO | 1.17.4 |
| RF24 (TMRh20) | 1.6.2 |

To build everything the way the check does, from the repository root:

```bash
bash tools/setup_arduino_cli.sh
python tools/build_firmware.py --hex-dir firmware-hex
```

**Per robot.** Both main boards get the same `RobotMain`; before flashing each one,
set `MY_ROBOT_ID` (0 on one robot, 1 on the other) and `MY_BASE_ROLE`
(`ROLE_ATTACKER` on one, `ROLE_DEFENDER` on the other) in `RobotLink.h`. The
nRF24L01+ goes on SPI1 with a 10 µF capacitor across its supply pins. `RobotMain`'s
two role files are generated from `Attacker_Chase_Aim_Kick_Line` and `Defender_Full`:
change those, then run `python tools/sync_robotmain.py`.

**Camera.** In `Goal_Cam.py` set `ATTACK_GOAL` to the colour of the goal the robot
attacks (`"yellow"` or `"blue"`), re-tune the LAB colour thresholds in the OpenMV
IDE's Threshold Editor under the arena's lighting, and set `DEBUG = False` for
matches, which runs faster. Then save the script to the camera as `main.py`.

**Calibration.** The IR ring needs its baselines captured and the line ring its
thresholds set: see the checklists on the [IR ring](boards/ir.md#bring-up-checklist)
and [Line ring](boards/line.md#bring-up-checklist) pages.
