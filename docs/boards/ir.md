# IR ring

The IR ring finds the ball. Sixteen TSSP58038 infrared receivers sit in a ring,
22.5° apart, around their own Teensy 4.1, which turns their readings into a ball
bearing and distance and sends them to the main board. It is the robot's primary
ball sensor; the camera only cross-checks it at short range.

| File | Where |
|---|---|
| KiCad project | [`PCB/IR/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/IR) (`IR_PCB`) |
| View in the browser | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_PCB.kicad_pcb) (KiCanvas) |
| Schematic PDF | [IR_PCB.pdf](../schematics/IR_PCB.pdf) |
| Interactive BOM | [IR_PCB.html](../ibom/IR_PCB.html) |
| Wiring, in plain language | [`PCB/Wiring/IR_PCB.pdf`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/IR_PCB.pdf) |
| 3D model | [`IR_Borred.step`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/IR/IR_Borred.step) |
| Firmware that ran at Incheon | [`Firmware/IR_Ball_Sensor/Code2_Calibrated`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/IR_Ball_Sensor/Code2_Calibrated) |
| Calibration tool | [`Firmware/IR_Ball_Sensor/Calibration`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/IR_Ball_Sensor/Calibration) |

## What is on it

| Reference | Part | Connections |
|---|---|---|
| IC1 | Teensy 4.1 | receiver channels on A0 to A15; ball link on Serial2 (TX2 pin 8, RX2 pin 7) |
| U2 to U17 | TSSP58038 receivers | 3.3 V, GND and output, one per channel |
| R1 to R16, C1 to C16 | one RC low-pass filter per channel | receiver output, resistor to the analog pin, capacitor to ground |
| C17 | capacitor across the 3.3 V rail | |
| J2 | 8-pin connector to the rest of the robot | 5 V, 3.3 V, GND, the ball link and the display lines |
| J1 | display header | I2C (SDA, SCL), 3.3 V, GND |
| Camera1, 1K | camera header from an earlier plan | pins 34 and 35, and reset through a 1 kΩ resistor to pin 36 |

**The filter values.** The IR wiring PDF and
[How the robot works](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Docs/HOW_IT_WORKS.md#41-ir-ball-ring--where-is-the-ball)
give each channel 10 kΩ and 0.22 µF (the capacitors in the photo below are marked
224, that is 0.22 µF), while the value fields in the KiCad files read 22k and 104.
The 10 kΩ × 0.22 µF time constant, 2.2 ms (about 72 Hz), sets how fast a moving ball
can be tracked.

The camera header is not used: the firmware reads the camera on the main board's
Serial2.

## How it finds the ball

![Intensity-weighted vector sum over the 16 receivers](../media/Diagrams/IR_Vector_Bearing.svg){ width="560" }

1. Read all 16 channels. Each reading becomes an intensity, baseline minus raw: the
   receivers pull their output down when they see IR, so a lower reading is a
   stronger signal. Anything at or below `NOISE_FLOOR = 12` counts as ambient.
2. Damp a lone bright channel whose neighbours are both dark (a reflection or a
   spike): a real ball always lights at least two adjacent receivers.
3. Sum one vector per lit receiver, weighted by its intensity; `atan2` of the sum is
   the ball's bearing. This is smooth across the 0°/360° wrap.
4. Report "ball seen" when the peak intensity reaches 60 and drop it below 35, so
   detection does not chatter at the edge of range.
5. Smooth the bearing (EWMA, α = 0.45) and send it, with the distance, to the main
   board as ASCII: `<dir>a` then `<dist>b`, with `500` meaning no ball.

This board's own baselines and gains are built into `Code2_Calibrated`. Its
baselines sit at about 1006 to 1007, just under the top of the 10-bit range, and
its gains are all within ±4 % of 1.0. Setting `USE_CALIBRATION 0` in `config.h`
builds the same code with default, uncalibrated values.

## Photos

![IR ring layout in KiCad](../media/Electronics/IR_PCB.png)

*IR ring layout in KiCad: the receivers round the edge, the Teensy in the middle.*

![IR ring schematic](../media/Electronics/IR_Schematic.png)

*The schematic. The [PDF](../schematics/IR_PCB.pdf) is the readable copy.*

![RC filters on the IR ring](../media/Electronics/IR_PCB_RC_Circuit.jpg)

*Per-channel RC filters on the built ring.*

## Bring-up checklist

Written from the IR wiring PDF and the firmware in
[`Firmware/IR_Ball_Sensor`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/IR_Ball_Sensor).

- [ ] Fit one 10 kΩ resistor and one 0.22 µF capacitor per channel (see the filter
      values above), and check the board against the
      [wiring PDF](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/IR_PCB.pdf).
- [ ] Power: 5 V to the Teensy's VIN and the 3.3 V rail to the receivers, with a
      100 µF bulk capacitor where 3.3 V comes in.
- [ ] Flash `Calibration` and open the Serial Plotter at 115200. It plots all 16
      channels. Remove the ball and type `b` to capture the no-ball baseline; each
      channel should idle near the top of the 10-bit range.
- [ ] Bring the ball up to each receiver in turn: its channel must drop. A channel
      that does not move points to a receiver or filter fault.
- [ ] Type `g` to print the `IR_baseline[]` and `IR_gain[]` block for
      `Code2_Calibrated`.
- [ ] Front is channel 15 (A15), and angles grow clockwise. Put the ball to the
      robot's right: the angle must be positive. If it is negative, or the board is
      mounted components-down, set `DIRECTION_SIGN` to −1 in `config.h`.
- [ ] Flash `Code2_Calibrated`. Its USB stream shows `det`, `ang`, `dist` and `pkCh`
      about 50 times a second.
- [ ] Connect the ball link to the main board's Serial4 and check the main board
      sees the ball (its IR input times out after 250 ms without a frame).
