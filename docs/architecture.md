# Architecture

Each robot is a federation of microcontrollers, not one big program. Every fast
sensor job runs on its own microcontroller and streams a compact result to the
**main board**, which fuses everything and drives the wheels and the kicker.

The IR ring, the line ring and the ultrasonics each need to be sampled fast and
continuously. Giving each its own microcontroller keeps those tight loops off the
main control processor, and the CRC-8-checked binary links (ultrasonic, line,
camera) mean a glitch on a wire is rejected rather than acted on.

## Boards and links

```mermaid
flowchart LR
    IR["IR ring<br>Teensy 4.1 · 16× TSSP58038"]
    LINE["Line ring<br>Teensy 4.1 · 4× QTR-MD-05A"]
    US["Ultrasonic board<br>Nano Every · 4× HC-SR04"]
    CAM["OpenMV H7 camera"]
    REF["RCJ Communication Module"]
    CAP["Capture HC-SR04"]
    MAIN["Main board<br>Teensy 4.1 · BNO055"]
    DRV["4× DRV8263H drivers"]
    MOT["4× Pololu 20D gearmotors<br>omni wheels"]
    LIM["Motor-current limiter<br>Nano Every"]
    KICK["Relay and 48 V solenoid"]
    PEER["Partner robot"]

    IR -->|"Serial4 · ASCII"| MAIN
    LINE -->|"Serial8 · 9 bytes · CRC-8"| MAIN
    US -->|"Serial3 · 13 bytes · CRC-8"| MAIN
    CAM -->|"Serial2 · 11 bytes · CRC-8"| MAIN
    REF -->|"Serial7 · GO/STOP"| MAIN
    CAP -->|"TRIG 20 · ECHO 21"| MAIN
    MAIN -->|"IN1/IN2 · SLEEP"| DRV
    DRV --> MOT
    DRV -->|"IPROPI"| LIM
    LIM -->|"DRVOFF"| DRV
    MAIN -->|"pin 22"| KICK
    MAIN -.-|"nRF24L01+ · 2.4 GHz"| PEER
```

The wiring-level block diagram of the whole electronics stack (select it to open it
at full size):

[![VVS Ballers electronics block diagram](media/VVS_Ballers_Electronics_Block_Diagram.png)](media/VVS_Ballers_Electronics_Block_Diagram.png)

The block diagram labels the camera frame 9 bytes; the frame the camera sends is
11 bytes ([Camera to main](firmware.md#camera-to-main-serial2-11-bytes)).

| Board | Microcontroller | Job | Firmware that ran at Incheon | Details |
|---|---|---|---|---|
| Main | Teensy 4.1 | Drive (4× DRV8263H), BNO055 heading, capture sensor, kicker relay, every link | `RobotMain` | [Main board](boards/main.md) |
| IR ring | Teensy 4.1 | Ball bearing and distance from 16 TSSP58038 receivers | `Code2_Calibrated` | [IR ring](boards/ir.md) |
| Line ring | Teensy 4.1 | White-line detection with 4× QTR-MD-05A (18 channels) | `Line_PCB_Detect` | [Line ring](boards/line.md) |
| Ultrasonic | Arduino Nano Every | Wall distances from 4× HC-SR04 | `Ultrasonic_NanoEvery` | [Ultrasonic board](boards/ultrasonic.md) |
| Power | none | 12 V, 5 V and 3.3 V rails and the 48 V solenoid supply | none | [Power board](boards/power.md) |
| Camera (no custom board) | OpenMV H7 | Goal, keeper and open-corner vision | `Goal_Cam.py` | [Firmware](firmware.md#camera) |
| Motor-current limiter (no custom board) | Arduino Nano Every | Coasts any motor whose current is above about 1 A | `Motor_Current_Limit_1A` | [Main board](boards/main.md#motor-current-limiter) |

The [Firmware README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/README.md)
marks the sketch each board ran at RoboCup 2026 and lists the bench and calibration
tools beside them.

### Links to the main board

All four sensor links run at 115200 baud. The byte layouts are on the
[Firmware](firmware.md#inter-board-protocols) page. The camera row is the attacker's
link; the defender's camera option (`USE_CAMERA`, off by default) reads the same
frame on Serial1 and allows 300 ms.

| Link | Main-board port (pins) | Frame | Check | Treated as lost after |
|---|---|---|---|---|
| IR ring | Serial4 (RX 16) | ASCII `<dir>a` … `<dist>b`; `500` means no ball | none | 250 ms without a frame |
| Ultrasonic board | Serial3 (RX 15, TX 14) | 13 bytes, sync `AA 55` | CRC-8 | 200 ms |
| Line ring | Serial8 (RX 34) | 9 bytes, sync `A5 5A` | CRC-8 | 200 ms |
| Camera | Serial2 (RX 7) | 11 bytes, sync `AA 55` | CRC-8 | 200 ms |
| Communication Module | Serial7 (RX7, TX7), GO/STOP on A12 and A13 | the referee module's own | - | - |
| Partner robot (RobotLink) | nRF24L01+ on SPI1 | 8-byte payload, sync `C3 3C` | CRC-8, plus the radio's own CRC | 750 ms without a heartbeat |

## Power

From the [Power](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Power_PCB.pdf)
and [Main](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Main_PCB.pdf)
wiring PDFs: the battery runs through a fuse and the main switch to a switched 12 V
node. Only the positive lead is fused and switched; ground is common to every board.

| Rail | Made by | Feeds |
|---|---|---|
| 12 V | the switched battery (12 V LiPo) | the four motor drivers, the three converter modules and the battery-capacity indicator |
| 5 V | step-down (buck) module | the main, IR, line and ultrasonic boards and the OpenMV camera |
| 3.3 V | step-down (buck) module | the main, IR and line boards (sensor and driver logic) |
| 48 V | step-up (boost) module | the solenoid kicker, switched by the relay on the main board |

The rules cap robot power at 48 V DC, so the solenoid rail sits at the legal ceiling
for the hardest legal kick, while logic and motors stay on the lower rails. On the
main board the Teensy 4.1 takes 5 V on VIN; the BNO055, the capture HC-SR04 and the
sensor logic run at 3.3 V; the four motor drivers take 12 V power and 3.3 V logic.

## Main-board pin map

| Function | Teensy 4.1 pins |
|---|---|
| Motor SLEEP (shared by all four drivers) | 6 |
| Motors M1 / M2 / M3 / M4, IN1 and IN2 | 2, 3 / 4, 5 / 9, 10 / 11, 12 |
| BNO055 IMU (Wire2) | SDA 25, SCL 24 |
| Capture HC-SR04 | TRIG 20, ECHO 21 |
| Kicker relay IN1 | 22 |
| IR link (Serial4 RX) | 16 |
| Ultrasonic link (Serial3 RX / TX) | 15 / 14 |
| Line link (Serial8 RX) | 34 |
| Camera link (Serial2 RX) | 7 |
| Communication Module (Serial7, GO/STOP) | RX7 / TX7, A12 / A13 |
| OLED (optional) | 18 / 19 |

The nRF24L01+ radio for role switching sits on SPI1. Its pins are set in
`RobotLink.h`, where each one is marked to be checked against the board on the
bench before wiring
([Comms README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Comms/README.md#1-hardware--wiring)).
