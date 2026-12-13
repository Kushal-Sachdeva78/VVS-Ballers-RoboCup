# Ultrasonic board

The ultrasonic board measures the distance to the walls. An Arduino Nano Every in
the middle of a round board fires four HC-SR04 sensors, one facing each side, and
streams the four distances to the main board in a CRC-checked frame. Ultrasound is
used because the Infrared league bans rangefinders that emit IR (ToF, LiDAR, IR
distance sensors): they would blind the other robots' ball sensors.

| File | Where |
|---|---|
| KiCad project | [`PCB/Ultrasonic/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic) (`Ultrasonic_PCB`) |
| View in the browser | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.kicad_pcb) (KiCanvas) |
| Schematic PDF | [Ultrasonic_PCB.pdf](../schematics/Ultrasonic_PCB.pdf) |
| Interactive BOM | [Ultrasonic_PCB.html](../ibom/Ultrasonic_PCB.html) |
| 3D model | [`Ultrasonic_PCB.step`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Ultrasonic/Ultrasonic_PCB.step) |
| Firmware that ran at Incheon | [`Firmware/Ultrasonic/Ultrasonic_NanoEvery`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Ultrasonic/Ultrasonic_NanoEvery) |
| Full write-up | [`Firmware/Ultrasonic/README_ultrasonic.md`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Ultrasonic/README_ultrasonic.md) |

There is no wiring PDF for this board; its pin map below is read from the board
file.

## What is on it

| Reference | Part | Connections |
|---|---|---|
| Arduino Nano | Arduino Nano Every (ABX00028, ATmega4809) | VIN and GND from the `5V` connector; TRIG and ECHO on D2 to D9; Serial1 on D0 and D1 |
| U1 to U4 | HC-SR04 | VCC on the 5 V input, TRIG, ECHO, GND |
| 5V | supply input | pin 1 to VIN and every sensor's VCC, pin 2 to GND |
| RX | link to the main board | pin 1 to D1 (TX), pin 2 to D0 (RX) |

| Index | Side | Sensor | Board edge | TRIG | ECHO |
|---|---|---|---|---|---|
| 0 | front | U4 | top | D8 | D9 |
| 1 | right | U3 | right | D4 | D5 |
| 2 | back | U2 | bottom | D6 | D7 |
| 3 | left | U1 | left | D2 | D3 |

"Front" here is the board edge that carries U4. On these robots the board is
mounted turned 180°, so the main firmware maps the sides as
`{US_BACK = 0, US_LEFT = 1, US_FRONT = 2, US_RIGHT = 3}`. If the board is ever
re-seated, that enum is the one place to change.

## How it measures

- **Opposite-pair pinging.** The board fires front and back together, then right
  and left. Two neighbouring sensors never sound at once, so none hears another's
  burst, and the cycle takes half as long as firing one at a time.
- **Distance** is echo time × speed of sound / 2, with the speed of sound corrected
  for temperature, `c = 331.4 + 0.6·T` m/s (`AMBIENT_TEMP_C`, 20 °C by default).
- **Filtering.** A median of the last three readings per sensor removes single
  outliers. On a missed echo a sensor holds its last good value for two cycles
  before it reports out of range.
- **Rate and range.** A full set of four runs at up to about 50 Hz
  (`MEASUREMENT_PERIOD_MS = 20`). Readings are clamped to 20 mm to 2600 mm; the
  field's long side is 243 cm.
- **Watchdog.** The board resets itself if its loop ever stalls for about a second.

The 13-byte frame it sends is on the
[Firmware](../firmware.md#ultrasonic-to-main-serial3-13-bytes) page.

## Photos

![Ultrasonic board layout in KiCad](../media/Electronics/Ultrasonic_PCB.png)

*Ultrasonic board layout in KiCad.*

![Ultrasonic board schematic](../media/Electronics/Ultrasonic_Schematic.png)

*The schematic. The [PDF](../schematics/Ultrasonic_PCB.pdf) is the readable copy.*

![Robot 2 from above, with the ultrasonic board on top](../media/Robots/Robot_2_Top_View.jpg){ width="70%" }

*Robot 2 from above: the ultrasonic board on top of the stack.*

## Bring-up checklist

Written from the board's
[README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Ultrasonic/README_ultrasonic.md#6-bench-check--tuning)
and firmware.

- [ ] Check the board against the [interactive BOM](../ibom/Ultrasonic_PCB.html).
- [ ] Feed the `5V` connector a clean 5 V: it powers the Nano Every's VIN and all
      four HC-SR04s, which need 5 V.
- [ ] In the Arduino IDE install *Arduino megaAVR Boards*, choose *Arduino Nano
      Every* and set *Registers emulation* to *None (ATMEGA4809)*. Upload
      `Ultrasonic_NanoEvery`.
- [ ] Open the Serial Monitor at 115200: it shows a live `F=… R=… B=… L=… mm` line
      with the update rate.
- [ ] Point each side at a wall 30 cm to 100 cm away: its value should read about
      that distance in millimetres and follow the board as it moves.
- [ ] Wave a hand in front of one side only: only that side's value should drop.
      If the wrong letter responds, re-order `TRIG_PIN[]` and `ECHO_PIN[]` in
      `config.h`, keeping each TRIG and ECHO pair together.
- [ ] For the best absolute accuracy set `AMBIENT_TEMP_C` to the room temperature:
      each 5 °C off is about 1 % of distance error.
- [ ] The board's TX is 5 V and the Teensy's RX is 3.3 V only: level-shift the TX
      down before it reaches the main board's Serial3 RX (pin 15).
- [ ] Run the motors with the board connected and watch for resets: on these
      robots the ultrasonic board reset when the motors drew current until a bulk
      capacitor was added.
