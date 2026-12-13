# Main board

The main board (Main PCB 2.0) carries the Teensy 4.1 that runs the robot. It reads
every sensor link, holds the heading with the BNO055, drives the four wheels through
four DRV8263H motor-driver carriers, and fires the kicker relay. Both robots use the
same board; only the role the firmware plays differs.

| File | Where |
|---|---|
| KiCad project | [`PCB/Main/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Main) (`Main_PCB_2.0`) |
| View in the browser | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.kicad_pcb) (KiCanvas) |
| Schematic PDF | [Main_PCB_2.0.pdf](../schematics/Main_PCB_2.0.pdf) |
| Interactive BOM | [Main_PCB_2.0.html](../ibom/Main_PCB_2.0.html) |
| Wiring, in plain language | [`PCB/Wiring/Main_PCB.pdf`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Main_PCB.pdf) |
| 3D model | [`Main_PCB_2.0.step`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Main/Main_PCB_2.0.step) |
| Firmware that ran at Incheon | [`Firmware/RobotMain`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/RobotMain), built from the role sketches [`Attacker_Chase_Aim_Kick_Line`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Attacker/Attacker_Chase_Aim_Kick_Line) and [`Defender_Full`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Defender/Defender_Full) |

The first main-board revision is kept in
[`Legacy/PCB/Main_v1`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Legacy/PCB/Main_v1).

## What is on it

| Reference | Part | Connections |
|---|---|---|
| IC1 | Teensy 4.1 | 5 V on VIN from the Power board |
| J1, J2, J3, J4 | DRV8263H motor-driver carriers, one per wheel, on 13-pin headers | GND, 3.3 V logic, SLEEP, IN1, IN2 and IPROPI for motors 1 to 4 |
| Gyro_Sensor1 | BNO055 breakout (Adafruit 2472) | 3.3 V, GND, SDA and SCL on Wire2 |
| Ultrasonic_Sensor1 | header for the capture HC-SR04 in the ball mouth | 3.3 V, TRIG, ECHO, GND |
| Solenoid1 | header for the 1-channel relay module that switches the solenoid | GND, 5 V, IN1 |
| IR_PCB, Line_PCB, US_PCB, Camera1 | 2-pin link headers | TX and RX of each link |
| C2, C3 | capacitors (value field 104) | across 3.3 V and across 5 V |
| J5 | RoboCupJunior Communication Module | GO/STOP outputs OUT1 and OUT2, and the module's UART |
| J6 | power for the Communication Module | 3.3 V, GND |
| OLED | optional display | SDA, SCL |
| 5V_Power1, 3.3V_Power1 | supply inputs from the Power board | 5 V and GND, 3.3 V and GND |

The motor drivers take their 12 V motor supply from the Power board; the
[pin map](../architecture.md#main-board-pin-map) lists every Teensy pin the
firmware uses.

## Motor-current limiter

A separate Arduino Nano Every sits beside the motor-driver carriers. It reads each
driver's IPROPI current output on A0 to A3 and pulls that driver's DRVOFF pin high
(D2 to D5), coasting the motor, whenever its current is above about 1 A; it releases
it as soon as the current is back under the limit. The Teensy still generates the
PWM on the IN pins. For this, each driver's DRVOFF is lifted off the ground rail and
wired to the Nano, which shares ground with the main board
([`Motor_Current_Limit_1A`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Motor_Current/Motor_Current_Limit_1A/Motor_Current_Limit_1A.ino)).
The [stall-current chart](../test-results.md#motor-current-at-a-stall) shows its
effect.

## Photos

![Main PCB 2.0 layout in KiCad](../media/Electronics/Main_PCB_2.0.png)

*Main PCB 2.0 layout in KiCad.*

![Main PCB 2.0 schematic](../media/Electronics/Main_PCB_2.0_Schematic.png)

*The schematic. The [PDF](../schematics/Main_PCB_2.0.pdf) is the readable copy.*

![The Nano Every current limiter between two motor-driver carriers on the main board](../media/Electronics/Arduino_Nano_Current_Controller.jpg)

*The Nano Every current limiter between two DRV8263H carriers on the main board.*

![5 V, 3.3 V and UART wiring at the main board](../media/Electronics/5V_3.3V_UART_Wiring.jpg)

*5 V, 3.3 V and UART wiring at the main board.*

## Bring-up checklist

Written from the [PCB README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/README.md),
the wiring PDF and the firmware. Bring up the [Power board](power.md) first.

- [ ] Check the bare board against the
      [wiring PDF](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Main_PCB.pdf)
      and the [interactive BOM](../ibom/Main_PCB_2.0.html) before soldering: every
      header in its place and the right way round.
- [ ] Before fitting the Teensy, the BNO055 and the driver carriers, connect the
      Power board and check 5 V and 3.3 V at `5V_Power1` and `3.3V_Power1`.
- [ ] Flash `RobotMain` (or a role sketch on its own for bench tests). In
      `RobotLink.h` set `MY_ROBOT_ID` (0 on one robot, 1 on the other) and
      `MY_BASE_ROLE` before flashing each robot.
- [ ] Open the Serial Monitor at 115200. If the firmware prints
      `BNO055 not found`, check the Wire2 wiring (SDA 25, SCL 24); the IMU is at
      address 0x28.
- [ ] At power-up keep the robot still and facing the way it should attack: the
      firmware averages 20 heading samples to define "forward". Turn the robot by
      hand and check the heading PID turns it back; `K_SIGN` sets the direction of
      the correction for the chassis wiring.
- [ ] With the wheels off the ground, check each motor runs and turns the way the
      drive tables in the role sketch (`moveSign`, `turnSign`) expect.
- [ ] The kicker relay is active-HIGH on this board (`RELAY_ACTIVE_LOW 0`): the
      coil must stay off from power-up. Check it with the solenoid supply
      disconnected before connecting the 48 V rail.
- [ ] Hold the ball in the mouth and watch the capture HC-SR04's reading. The
      attacker counts the ball as captured after two pings in a row under 45 mm;
      the defender starts its clearing kick when the reading drops under 50 mm.
- [ ] Connect the IR, line, ultrasonic and camera links one at a time. The attacker's
      debug line marks the ultrasonic, line and camera links `(STALE)` when no valid
      frame has arrived for 200 ms; none should stay stale. For the IR link watch
      `dir=` (the ball is dropped after 250 ms without a frame).
- [ ] Attacker only: wave a goal to the robot's right while it holds the ball; it
      must turn right. If it turns away, flip `AIM_TURN_SIGN`.
- [ ] Fit the motor-current limiter: DRVOFF lifted from ground to D2 to D5 of the
      Nano Every, IPROPI to A0 to A3, common ground.
