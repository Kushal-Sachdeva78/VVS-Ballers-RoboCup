# Firmware

Every board runs its own firmware: C++ Arduino sketches on the three Teensy 4.1
boards and the two Arduino Nano Everys, and a MicroPython script on the OpenMV H7
camera. This page explains what each part does, the state machines on the main
board, and the frames the boards send each other. The code is in
[`RoboCup Internationals 2025-26/Firmware`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware);
how to build and flash it is in the [build guide](build-guide.md#flashing).

## What runs where

| Board | Ran at Incheon 2026 | Tools beside it |
|---|---|---|
| Main (Teensy 4.1) | [`RobotMain`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/RobotMain): one build that runs the attacker or the defender | `Attacker_Chase_Aim_Kick_Line` and `Defender_Full`, the two role sources, which also run alone for bench tests; `Ultrasonic_Receiver_MainBoard`, a reference parser |
| IR ring (Teensy 4.1) | [`Code2_Calibrated`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/IR_Ball_Sensor/Code2_Calibrated) | `Calibration`: baseline capture and Serial Plotter readout |
| Line ring (Teensy 4.1) | [`Line_PCB_Detect`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Line_Sensor/Line_PCB_Detect) | `Line_PCB_Raw_Reader`: raw values for setting thresholds |
| Ultrasonic (Nano Every) | [`Ultrasonic_NanoEvery`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Ultrasonic/Ultrasonic_NanoEvery) | |
| Motor-current limiter (Nano Every) | [`Motor_Current_Limit_1A`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware/Motor_Current/Motor_Current_Limit_1A) | |
| Camera (OpenMV H7) | [`Goal_Cam.py`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Camera/Goal_Cam.py) | `Goal_Cam_Ball.py`: the same frame with an orange-ball overlay, for tuning |

Earlier and alternative versions are kept in
[`Legacy/Firmware`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Legacy/Firmware).

## Main board

### Control loop and heading hold

The main loop polls every link, the capture sensor and the kicker on each pass, and
runs the control step at 100 Hz. The BNO055 sits on `Wire2` (address 0x28) in
IMUPLUS mode: gyro and accelerometer fusion with the magnetometer ignored, so nearby
motors and steel cannot pull the heading. At boot the firmware averages 20 heading
samples to define "forward"; a PID then holds it:

```text
Kp = 6.0,  Ki = 0.0,  Kd = 0.5,  MAX_CORRECTION = 200,  loop = 100 Hz
correction = K_SIGN · (Kp·err + Ki·∫err + Kd·dErr),   err = wrap180(heading − setpoint)
```

`K_SIGN` sets the sense of the correction for the chassis wiring (−1 on these
robots). The defender also ignores heading errors under 3° and relaxes its heading
when parked, so it does not slowly turn after gyro drift.

### Driving without turning

The four omni wheels sit in a diamond, each on a DRV8263H in PH/EN mode: one pin sets
the direction and the other carries the PWM (speed clamped to ±255). Two sign tables
mix the wheel commands:

- `moveSign[sector][motor]`: the four wheel signs for forward, right, left and back;
- `turnSign[4] = {-1, +1, -1, +1}`: the spin-in-place mix.

`driveSector(sector, speed, correction)` is `moveSign·speed + turnSign·correction`.
With `speed = 0` only the turn term is left, a pure spin in place, which is how the
attacker aims. If any wheel command would pass 255, all four are scaled down
together, so the direction of travel and the heading are kept at full speed. The
defender also has `driveXY(vx, vy, corr)`, which mixes a forward and a sideways
velocity.

### Attacker

`Attacker_Chase_Aim_Kick_Line` picks one behaviour on every 100 Hz pass, in this
order of priority:

```mermaid
flowchart TD
    A{"Ball captured?<br>two pings under 45 mm"} -- yes --> AIM["AIM<br>spin in place until the open corner<br>is within 5°, then kick"]
    A -- no --> B{"Boundary confirmed?<br>line and ultrasonic agree<br>for 3 passes"}
    B -- yes --> AVOID["AVOID<br>drive away from the closest<br>confirmed boundary"]
    B -- no --> C{"Ball seen?<br>IR ring, or the camera<br>when the ring loses it"}
    C -- yes --> CHASE["CHASE<br>drive toward the ball at speed 250"]
    C -- no --> IDLE["IDLE<br>stop"]
```

- **Chase.** The IR bearing picks a drive sector: forward when `|dir| ≥ 150` (on this
  robot a ball straight ahead reads near ±180°), right or left in the side wedges,
  back around 0. The heading PID keeps the robot square while it drives.
- **Boundary escape.** A side counts as the field boundary only when both sensors
  agree: that side's ultrasonic reads under 300 mm *and* the line array on that side
  sees white. The same side must qualify on 3 passes in a row (`AVOID_CONFIRM`). If
  the line or the ultrasonic link is stale, no escape fires: the robot never acts on
  data it cannot trust. An out-of-bounds penalty takes the robot off for a minute
  and cancels any goal scored meanwhile, so both a false escape and a missed one
  cost a lot; requiring two sensors to agree guards against both.
- **Aim.** When the ball is captured the robot holds its current heading. Each time
  the camera reports the goal it sets `aimHeading = heading + AIM_TURN_SIGN ·
  openCornerBear` and spins in place (drive speed 0) until the open corner is within
  5° ahead. If the goal leaves the frame, `aimHeading` is left alone and the robot
  holds its last good aim on the gyro.
- **Kick.** The kicker fires only when the ball is captured and the aim is good
  (`REQUIRE_GOAL_TO_KICK 1`, the match setting; 0 kicks on capture alone, for bench
  tests).

![Aiming at the open corner beside the keeper](media/Diagrams/Open_Corner_Aiming.png){ width="420" }

The attacker's kicker is a small state machine:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> K_IDLE
    K_IDLE --> K_KICKING: captured and aimed, coil on
    K_KICKING --> K_COOLDOWN: after KICK_MS (500 ms), coil off
    K_COOLDOWN --> K_IDLE: after KICK_COOLDOWN_MS (1500 ms)
```

Above the state machine, a guard forces the coil off and moves to `K_COOLDOWN` if it
has ever been on for `KICK_MAX_ON_MS` (600 ms): a solenoid must never stay latched
on. At boot the relay pin is driven to its release level *before* it becomes an
output, so a wrong polarity setting cannot hold the coil on at power-up. The relay
is on pin 22, active-HIGH on this board, and the solenoid runs from the 48 V rail.

### Defender

`Defender_Full` is a goalkeeper state machine:

```mermaid
stateDiagram-v2
    [*] --> GUARD
    GUARD --> TRACK: ball seen
    TRACK --> CLEAR: ball in the capture zone
    TRACK --> GUARD: ball lost
    CLEAR --> RECOVER: after CLEAR_PUSH_MS (450 ms)
    RECOVER --> GUARD: back in depth and centred, or after 1200 ms
```

- **GUARD** centres the keeper in the goal mouth (the difference between the left and
  right ultrasonics) and holds its distance from the goal.
- **TRACK** slides along the goal to stay in front of the ball with a lateral PID
  (Kp 3.0), with an intercept boost when the ball's bearing changes fast.
- **CLEAR** pushes forward (`CLEAR_PUSH_VY = 200`) to knock the ball away; with the
  camera option on (`USE_CAMERA`, off by default) it also steers toward the open
  corner.
- **RECOVER** re-homes depth and re-centres, then returns to GUARD.

With `USE_COMMS` set (off by default) a fifth state, `STOPPED`, follows the referee
module: the keeper stops when the module says stop and goes back to GUARD on go.

**Staying on the D.** No robot may be fully inside the penalty area, so the keeper
rides the edge of the goal area instead of sitting in it. The back ultrasonic gives
the continuous distance from the goal (the depth PID's reference, 220 mm), and the
line ring marks the box edges: the front array stops the keeper drifting up-field
past the box line, and the right and left arrays mark the corners. A back-wall
safety check never lets it reverse into its own goal when the back wall is closer
than 90 mm.

The defender's clearing kick is shorter than the attacker's:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> K_READY
    K_READY --> K_ARMING: ball in the capture zone
    K_ARMING --> K_FIRING: after 250 ms, coil on
    K_FIRING --> K_COOLDOWN: after 100 ms, coil off
    K_COOLDOWN --> K_READY: after 2000 ms
```

### Role switching (RobotLink)

`RobotMain` is one build for both robots. It contains both roles, generated from the
two role sketches by
[`tools/sync_robotmain.py`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/tools/sync_robotmain.py),
and a 2.4 GHz nRF24L01+ link,
[RobotLink](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Comms/README.md),
that decides each loop which role to run. The two robots differ only in
`MY_ROBOT_ID` (0 or 1) and `MY_BASE_ROLE`, set in `RobotLink.h` before flashing.
When the role changes, the outgoing role's safe-stop turns the motors off and
releases the solenoid first.

| Situation | Role |
|---|---|
| Boot, no partner heard yet | defender (the goal is never left open) |
| Partner alive | the robot's base role |
| Partner lost (no heartbeat for 750 ms) | defender, at once |
| Partner back, base role attacker | stays defender until the next referee GO edge, or a timed resume |
| Base role defender | always defender |

Heartbeats go out every 100 ms, and the alive or lost decision is debounced over
300 ms. If the radio is missing or does not start, each robot plays its base role
and never waits on the radio.

!!! note "`refereeGo()` is a stub"
    `refereeGo()` in `RobotMain.ino` always returns `false`. Because `RobotMain`
    calls `RobotLink.setRefereeGo()` on every pass, RobotLink treats the GO line as
    wired, and an attacker-base robot then only returns to attacking on a rising GO
    edge, which the stub never gives. So in this build the timed resume never runs:
    with a working radio the attacker-base robot starts as keeper and stays keeper;
    with no radio fitted, or one that fails to start, each robot plays its base
    role. The [RobotMain README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/RobotMain/README.md#referee-go-refereego-is-a-stub)
    gives the two ways to change it.

The [Comms README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Comms/README.md#7-bench-test-procedure)
has a five-step bench test for the link (both alive, kill one, restore it, simulate
kick-off, dead radio), to be ticked off on real hardware before a match.

## Inter-board protocols

Three of the four sensor links are short binary frames that share one design: a
2-byte sync header, a little-endian payload, a CRC-8 and a stale timeout. The
ultrasonic, line and camera links all use the same CRC-8, so the main board rejects
any corrupted frame, and a link that has sent no valid frame for about 200 ms is
treated as dead rather than trusted. The IR link is the exception: plain delimited
ASCII with no checksum. All four sensor links run at 115200 baud, 8N1.

### CRC-8

Polynomial 0x07, initial value 0x00, no reflection and no final XOR (the variant
also known as CRC-8/SMBUS; its check value for the ASCII bytes `123456789` is
`0xF4`). It covers the payload, from the byte after the sync header up to the byte
before the CRC. The same function appears in the main board's decoders, the line and
ultrasonic boards, and the camera script:

```c
static uint8_t crc8(const uint8_t *d, uint8_t n) {
  uint8_t c = 0x00;
  while (n--) {
    c ^= *d++;
    for (uint8_t b = 0; b < 8; b++)
      c = (c & 0x80) ? (uint8_t)((c << 1) ^ 0x07) : (uint8_t)(c << 1);
  }
  return c;
}
```

```python
def crc8(data):
    # CRC-8, poly 0x07, init 0x00 - byte-identical to us_crc8() on the main board.
    c = 0
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if (c & 0x80) else (c << 1) & 0xFF
    return c
```

For example, a line frame in which only the front array sees the line, with three
white channels and sequence number 0x2A, is `A5 5A 02 00 03 00 00 2A BE`: the CRC of
the six payload bytes `02 00 03 00 00 2A` is `0xBE`.

### Ultrasonic to main (Serial3, 13 bytes)

```text
[0]=0xAA [1]=0x55 | F.lo F.hi R.lo R.hi B.lo B.hi L.lo L.hi | status | seq | crc8
  distances: uint16 mm, little-endian, in the board's order front, right, back, left
  status:    2 bits per sensor, F = bits 1:0, R = 3:2, B = 5:4, L = 7:6
             0 = OK, 1 = out of range (mm = MAX_RANGE), 2 = held (coasting)
  seq:       +1 per frame, so gaps show dropped frames or a board reset
  crc8:      over bytes [2..11]
```

### Camera to main (Serial2, 11 bytes)

```text
[0]=0xAA [1]=0x55 [2]=flags [3]=attackBearing(i8) [4]=attackDist(u8)
[5]=openCornerBear(i8) [6]=keeperBearing(i8) [7]=ownGoalBearing(i8)
[8]=ballBearing(i8) [9]=ballDist(u8) [10]=crc8
  flags: bit0 attackGoalSeen, bit1 ownGoalSeen, bit2 keeperSeen, bit3 ballSeen
  bearings in degrees, + = right of the robot's forward axis
  distances in coarse cm, 255 = far or unknown
  crc8: over bytes [2..9]
```

### Line to main (Serial8, 9 bytes)

```text
[0]=0xA5 [1]=0x5A [2]=mask [3..6]=count[0..3] [7]=seq [8]=crc8 (over [2..7])
  mask bits: bit0 right, bit1 front, bit2 left, bit3 back
  count[i]:  white channels on that array (diagnostics)
```

The line board sends one frame every 2 ms (500 Hz). Both role sketches decode the
same frame.

### IR to main (Serial4, ASCII)

```text
"<dir>a\t\r\n<dist>b\t\r\n"
```

`a` ends the direction field, `b` ends the frame, and `500` means no ball. The
delimiters and the `500` sentinel are the only framing; the main board reads the
distance only to stay in step, and drops the ball after 250 ms without a frame. On
the main board the IR bearing uses a reversed convention: a ball straight ahead
reads near ±180°.

### Robot to robot (RobotLink, 8 bytes)

```text
[0]=0xC3 [1]=0x3C [2]=robotId [3]=baseRole [4]=currentRole [5]=state [6]=seq [7]=crc8 (over [2..6])
  state: bit0 = alive / running
```

The nRF24L01+ adds its own hardware CRC underneath, as a second check.

## Sensors in brief

- **IR ring:** intensity-weighted vector sum over all 16 receivers, with
  hysteresis and smoothing ([IR ring](boards/ir.md#how-it-finds-the-ball)).
- **Line ring:** per-channel thresholds; an array sees the line when two or more of
  its channels read white ([Line ring](boards/line.md#how-it-sees-the-line)).
- **Ultrasonic:** opposite-pair pinging, temperature compensation, median of three
  ([Ultrasonic board](boards/ultrasonic.md#how-it-measures)).

### Camera

[`Goal_Cam.py`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Firmware/Camera/Goal_Cam.py)
runs on a forward-facing OpenMV H7 with no mirror. It does the one job no other
sensor can: find the goal and the keeper. Its settings are locked (RGB565 at QVGA,
fixed exposure, gain and white balance) so the colour thresholds stay stable through
a match. Each frame it finds the largest yellow or blue goal blob (LAB thresholds)
and the largest dark blob overlapping it, the keeper, and computes:

- `attackBearing`: (blob centre − image centre) × horizontal field of view ÷ image
  width; + means the goal is to the robot's right;
- `openCornerBear`, the aim: with a keeper in the goal, it splits the goal at the
  keeper and aims at the middle of the larger open part; with no keeper it aims at
  the far corner, inset a little so the ball still goes in;
- `attackDist` (coarse, from the goal's width in pixels), `keeperBearing` and
  `ownGoalBearing`.

It also finds the orange ball and sends its bearing and a coarse distance. The IR
ring stays the primary ball sensor: the attacker chases the camera's ball only when
the ring has lost it, and within 25 cm (`CAM_BALL_NEAR_CM`) trusts the camera's
bearing when the two disagree by more than 35°. The camera's UART(3) (P4 TX, P5 RX)
connects to the main board's Serial2.

## Tuning reference

| Constant | Value | Where and why |
|---|---|---|
| Heading PID | Kp 6.0, Ki 0, Kd 0.5 | all main-board sketches |
| Control loop | 100 Hz | all main-board sketches |
| `BOUNDARY_MM` | 300 mm | attacker: line and ultrasonic must agree under this to escape |
| `AVOID_CONFIRM` | 3 passes | attacker: boundary debounce |
| `KICK_AIM_TOL_DEG` | 5° | attacker: kick only when the open corner is this close to dead ahead |
| `CAPTURE_BALL_MM` | 45 mm (attacker), 50 mm (defender) | ball in the capture mouth |
| `KICK_MS`, cooldown, max-on | 500, 1500, 600 ms | attacker kicker |
| `BACK_STANDOFF_MM` | 220 mm | defender: back-ultrasonic distance from the goal |
| `KP_LAT`, `KP_DEPTH` | 3.0, 1.2 | defender lateral and depth PIDs |
| IR detect on / off | 60 / 35 | IR ring hysteresis |
| IR `NOISE_FLOOR` | 12 | IR ring ambient rejection |
| Line "sees line" | 2 or more white channels | line ring |
| Ultrasonic range, rate | 20 to 2600 mm, about 50 Hz | ultrasonic board |

## Known caveats

1. The camera is read on the main board's Serial2 (RX2, pin 7), not on the camera
   header on the IR board (pins 34 and 35).
2. The ultrasonic board's TX is 5 V and the Teensy's RX is 3.3 V only: level-shift
   it.
3. The ultrasonic side enum on the main board matches these robots, where the board
   is mounted turned 180°; change it in one place if the board is re-seated.
4. `refereeGo()` is a stub (see [Role switching](#role-switching-robotlink)).

Everything on this page traces to the firmware and to
[How the robot works](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/Docs/HOW_IT_WORKS.md);
when in doubt, the code and the wiring PDFs are the source of truth.
