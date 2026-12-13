# Line ring

The line ring keeps the robot inside the field. A plus-shaped board under the
chassis carries four QTR-MD-05A reflectance arrays facing the floor, one on each
side, and a Teensy 4.1 that decides, 500 times a second, which sides are over a
white line and sends that to the main board.

| File | Where |
|---|---|
| KiCad project | [`PCB/Line/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Line) (`Line_PCB`) |
| View in the browser | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.kicad_pcb) (KiCanvas) |
| Schematic PDF | [Line_PCB.pdf](../schematics/Line_PCB.pdf) |
| Interactive BOM | [Line_PCB.html](../ibom/Line_PCB.html) |
| Wiring, in plain language | [`PCB/Wiring/Line_PCB.pdf`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Line_PCB.pdf) |
| 3D model | [`Line_PCB.step`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Line/Line_PCB.step) |
| Firmware that ran at Incheon | [`Firmware/Line_Sensor/Line_PCB_Detect`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Line_Sensor/Line_PCB_Detect) |
| Calibration tool | [`Firmware/Line_Sensor/Line_PCB_Raw_Reader`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Line_Sensor/Line_PCB_Raw_Reader) |

## What is on it

| Reference | Part | Connections |
|---|---|---|
| Teensy 4.1 | Teensy 4.1 | 5 V on VIN; 18 sensor outputs on A0 to A17; emitter control on D6; link on Serial7 |
| Color Sensor 1 to 4 | 8-pin headers for the four QTR-MD-05A arrays | five outputs (three on the fourth), emitter control, 3.3 V, GND |
| 5V IN | supply input | 5 V, GND |
| J5 | sensor supply | 3.3 V, GND |
| J6 | link to the main board | TX and RX of Serial7 |
| C1 to C5 | decoupling and bulk capacitors | |

| Array | Faces | Channels | Teensy pins |
|---|---|---|---|
| QTR1 | right | 5 | A0 to A4 |
| QTR2 | front | 5 | A5 to A9 |
| QTR3 | left | 5 | A10 to A14 |
| QTR4 | back | 3 (OUT1 to OUT3; OUT0 and OUT4 not connected) | A15 to A17 |

All four arrays share one emitter line, CTRL_ODD, on D6 (high turns the emitters
on). The firmware and the main board's decoder use the same array-to-side mapping.

## How it sees the line

On the team's field the white line reads *lower* than the green carpet (raw values
under about 180 on the 12-bit ADC). Each channel has its own threshold, about 200 in
the shipped code, with an optional hysteresis band (`HYST`, 0 by default). An array
"sees the line" when at least two of its channels read white, and the board sends
the four results as one 9-byte frame with a CRC-8 on Serial7 at 115200
([frame layout](../firmware.md#line-to-main-serial8-9-bytes)).

An alternative detector that learns each channel's green level at boot,
`Line_PCB_Baseline`, is kept in
[`Legacy/Firmware/Line_Sensor`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Legacy/Firmware/Line_Sensor);
it sends the same frame.

## Photos

![Line ring layout in KiCad](../media/Electronics/Line_PCB.png)

*Line ring layout in KiCad: an array header at the end of each arm, the Teensy in the
middle.*

![Line ring schematic](../media/Electronics/Line_Schematic.png)

*The schematic. The [PDF](../schematics/Line_PCB.pdf) is the readable copy.*

![Robot 1 from below, with the line ring under the base](../media/Robots/Robot_1_Bottom_View.jpg){ width="70%" }

*Robot 1 from below: the line ring under the base, an array at the end of each arm.*

## Bring-up checklist

Written from the Line wiring PDF and the firmware in
[`Firmware/Line_Sensor`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Line_Sensor).

- [ ] Check the board against the
      [wiring PDF](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Line_PCB.pdf)
      and the [interactive BOM](../ibom/Line_PCB.html).
- [ ] Power: 5 V to the Teensy's VIN; 3.3 V to the sensor rail with a 100 µF bulk
      capacitor, and a 0.1 µF ceramic capacitor close to each array's connector.
      Ground is common.
- [ ] Fit the arrays so QTR1 faces right, QTR2 front, QTR3 left and QTR4 back.
- [ ] Flash `Line_PCB_Raw_Reader` and open the Serial Monitor at 115200. It turns the
      emitters on and prints every channel's raw value. Slide white and green under
      each array and note both readings for every channel.
- [ ] In `Line_PCB_Detect`, set each channel's entry in `WHITE_THRESH` to about
      halfway between its white and green readings. If white reads *higher* than
      green on your sensors, set `WHITE_ABOVE_THRESHOLD` to 1.
- [ ] Flash `Line_PCB_Detect`. Its debug line, every 200 ms, shows the side flags
      (`R`, `F`, `L`, `B`), the white count per array and the raw values. Put each
      array over a line and check that only its flag sets. If a channel flickers at
      the edge of a line, set `HYST` to a few counts.
- [ ] Connect TX7 (pin 29) to the main board's RX8 (pin 34). The attacker's debug
      line shows the flags as `LN[RFLB]` and marks the link `(STALE)` if no valid
      frame arrives for 200 ms.
