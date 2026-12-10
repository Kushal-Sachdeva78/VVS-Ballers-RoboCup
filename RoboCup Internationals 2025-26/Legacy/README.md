# Legacy / archive

Superseded designs, kept for history and reference. **Nothing here is the current
build** — see the top-level `Firmware/`, `PCB/`, and `CAD/` for what the robot
actually runs and uses today.

## What's here and why it was replaced

### `Firmware/Attacker/`
- **`Attacker_Chase_Aim_Kick`** — the attacker *before* the line ring was added. It
  flees walls on **ultrasonic alone**. Superseded by
  `Firmware/Attacker/Attacker_Chase_Aim_Kick_Line`, which only flees when the line
  ring **and** ultrasonics agree (far fewer false escapes; safer against the
  out-of-bounds penalty).
- **`IR_Ball_Chase_Avoid_Angle`** — the original foundation sketch: IR chase +
  ultrasonic avoidance + heading hold + **HC-05 Bluetooth telemetry**, no camera. The
  current attacker grew out of this; kept because its comments document the drive
  base and parsers it all started from.

### `Firmware/Defender/`
- **`Defender_NoLine`** — a simple bang-bang goalkeeper using **ultrasonics only**
  (back-wall standoff band + side-wall avoidance + IR left/right tracking), no line
  ring and no state machine. A dependable fallback; superseded by `Defender_Full`,
  which uses the line ring as the primary box reference.

### Sketches that did not run at RoboCup 2026 (moved here in December 2026)
- **`Code2_Refined`** (the IR ring sketch with default, uncalibrated baselines and
  gains) is no longer kept here: it is merged into
  `Firmware/IR_Ball_Sensor/Code2_Calibrated`, the sketch that ran at Incheon, as the
  `USE_CALIBRATION 0` setting in its `config.h`. Its last copy is in the git history.
- **`Firmware/Line_Sensor/Line_PCB_Baseline`** — the alternative line detector: it
  learns each channel's green level for 1 s at boot, then flags white on a drop
  below that baseline. `Firmware/Line_Sensor/Line_PCB_Detect` (fixed per-sensor
  thresholds) is the one that ran at Incheon; both send the same 9-byte frame.
- **`Firmware/Motor_Current/Motor_Current_Supervisor`** — the stall-timer version
  of the motor-current limiter: a motor must stay above 1 A for 200 ms before it is
  coasted for 400 ms. `Firmware/Motor_Current/Motor_Current_Limit_1A`, which coasts
  a motor as soon as it is above ~1 A, is the one that ran at Incheon.

### `PCB/Main_v1/`
- The **first main-board revision** (`Main_PCB`), replaced by `PCB/Main`
  (`Main_PCB 2.0`).

### `CAD/`
- **`Old_Models/`** and **`Unused/`** — earlier chassis, motor-bracket, and
  support-beam studies that were iterated past.
- **`Old_Models/Motor_Bracket/`** also holds two models that are not the team's
  work: `pololu-20d-mm-metal-gearmotor-bracket` and
  `20d-metal-gearmotor-25-31-with-extended-motor-shaft` (`.step` and `.stl`), CAD
  models of the Pololu 20D gearmotor bracket and a 20D gearmotor, exported from
  SolidWorks in 2016 and 2017. They are not covered by this repository's licences.

> These were **archived rather than deleted** so the design history — and the
> "why we changed it" — stays available.
