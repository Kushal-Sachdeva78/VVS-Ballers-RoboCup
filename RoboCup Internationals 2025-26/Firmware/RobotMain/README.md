# RobotMain — combined firmware (one build, either role)

The single firmware that makes inter-robot role switching real: it runs **both**
behaviours and lets [`RobotLink`](../Comms/RobotLink) pick which one each loop.

> partner alive → play your base role · partner lost → **cover the goal as keeper**

Flash the **same** sketch to both robots; they differ only by two `#define`s.

## Files

| File | What it is |
|---|---|
| `RobotMain.ino` | Thin dispatcher: `RobotLink.update()` → run `attackerLoop()` or `defenderLoop()`, and safe-stop the outgoing role on a switch. |
| `Roles.h` | Declares the role entry points. |
| `AttackerRole.cpp` | The attacker body, **generated** from `../Attacker/Attacker_Chase_Aim_Kick_Line`, wrapped in an anonymous namespace. |
| `DefenderRole.cpp` | The defender body, **generated** from `../Defender/Defender_Full` (its `config.h` inlined). |
| `RobotLink.h` / `.cpp` | A copy of the radio module. The master copy is `../Comms/RobotLink`. |

The two `*Role.cpp` are **generated copies** — they're wrapped in anonymous
namespaces so the two sketches' identical globals (`setMotor`, `crc8`, …) and
clashing `#define`s (`CAPTURE_BALL_MM` 45 vs 50, the two kicker tables) stay
isolated and link cleanly. Edit the **canonical** Attacker/Defender sketches and
regenerate these, not the copies.

To regenerate, run this from the repository root:

```
python tools/sync_robotmain.py
```

It rewrites `AttackerRole.cpp` and `DefenderRole.cpp` from the canonical sketches,
inlining the headers each sketch includes from its own folder (such as `crc8.h`
and `kicker.h`), and copies `RobotLink.h` / `.cpp` from `../Comms/RobotLink`. It
also keeps the copies of the shared headers in [`../Shared`](../Shared) beside
the sketches that use them. It touches only the files that are out of date. The
firmware build check runs `python tools/sync_robotmain.py --check` and fails if
any of these files does not match its source. The script's docstring lists
exactly what the generator does.

## Set up per robot

1. In **`RobotLink.h`** set, on each robot:
   ```c
   #define MY_ROBOT_ID   0               // 0 on one robot, 1 on the other
   #define MY_BASE_ROLE  ROLE_ATTACKER   // ATTACKER on one, DEFENDER on the other
   ```
2. Install the **RF24** library (TMRh20). Wire the nRF24L01+ on **SPI1** (CE/CSN
   per `RobotLink.h`, all `>>> BENCH-VERIFY`'d) with a 10 µF cap across its VCC/GND.
3. Build for **Teensy 4.1** and flash the same sketch to both robots.

> **Before a match, compile in the Arduino IDE and run the**
> [bench test](../Comms/README.md#7-bench-test-procedure). The standalone
> `Attacker_Chase_Aim_Kick_Line` and `Defender_Full` sketches are the sources of the
> two role files and still build on their own for bench tests.

## How dispatch works

- `setup()` initialises **both** role units once (they share one chassis; only the
  active role drives each pass).
- Each loop: `RobotLink.update()` arbitrates the role; the dispatcher runs that
  role's loop. On a role change it calls the **outgoing** role's `…SafeStop()`
  (motors off + solenoid released) so nothing is left latched across the switch.
- No nRF24 fitted, or it fails to init → each robot plays its static `MY_BASE_ROLE`
  (graceful degradation; the robot never stalls).

See [`../Comms/README.md`](../Comms/README.md) for the link protocol, arbitration
rules, fail-safe details, and the bench-test procedure.

## Referee GO: `refereeGo()` is a stub

`refereeGo()` in `RobotMain.ino` always returns `false`; it does not read the
Communication Module's GO line yet. Read with the code as it is, that has a side
effect worth knowing:

- `loop()` calls `RobotLink.setRefereeGo(refereeGo())` on every pass, and RobotLink
  treats any call to `setRefereeGo()` as "GO is wired" (`_refGoUsed` in
  `RobotLink.cpp`). From then on, a robot whose base role is attacker only switches
  to attacker on a rising GO edge, and the stub never gives one.
- So the timed resume (`PROMOTE_RESUME_MS`, 3 s) never runs in this build. With a
  working radio, the attacker-base robot starts as keeper (the boot role) and stays
  keeper. With no nRF24 fitted, or one that fails to start, each robot plays its
  static `MY_BASE_ROLE` and the radio logic is bypassed.

To get the timed resume, remove the `RobotLink.setRefereeGo(refereeGo());` line:
RobotLink then never sees a call and falls back to `PROMOTE_RESUME_MS`. To get the
kick-off behaviour instead, make `refereeGo()` return the GO state; `commsRunning()`
in `Defender_Full` (behind `USE_COMMS`, off by default) shows how the GO/STOP pins
are read. The repository does not record whether `RobotMain` ran at Incheon.
