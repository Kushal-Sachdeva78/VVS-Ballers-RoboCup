# Season history

From LEGO EV3 robots to two robots designed and built around the Teensy 4.1. Each
season has its own folder in the repository.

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

## 2025-26: Internationals (RoboCup 2026, Incheon)

Two autonomous Soccer Infrared robots, an attacker and a defender: a Teensy 4.1
multi-board stack with an IR ball ring, a line ring,
ultrasonic ranging, an OpenMV goal camera and a 48 V solenoid kicker, on a 3D-printed
chassis with self-designed omni wheels. The firmware, the KiCad boards and the
Fusion 360 CAD are all in
[`RoboCup Internationals 2025-26`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26),
and the rest of this site describes them.

The team was two: Kushal Sachdeva (team leader; electronics, firmware and CAD) and
Darsh Goel (mechanical: assembled both robots, set the sensor positions and helped
design the omni wheels). From the team description paper: work on this year's
robots started in February 2026, at about four hours a day from February to May and
eight to ten hours a day from 7 to 27 June, in a robotics room set up at one of our
homes. Tasks were planned in Notion with a member and a deadline each, the board,
CAD and code files were shared on Google Drive, and daily task lists went round a
WhatsApp group. Half the funding came from sponsors and half from parents.

### Lessons and next version

- **What failed:** at a stall the motor drivers overheated, the ultrasonic board
  reset when the motors drew current, and the IR ring's bearing was unreliable with
  the ball close to the robot.
- **What we changed:** with our mentor's help, a separate Nano Every (Kushal's
  idea) now cuts any motor above about 1 A, a bulk capacitor stopped the ultrasonic
  resets, and smoothing plus camera fusion fixed the IR ring at short range
  ([Test results](test-results.md)).
- **Next version:** wire the referee module's GO signal into `refereeGo()` so role
  switching resumes cleanly after a stoppage, move the current limiting onto the
  main board, and correct the Power board's `24V_Out1` label in its next revision.

## 2025-26: Nationals (India), 1st place

Two robots. The attacker was fully custom, a Teensy 4.1 with our own IR ring board,
playing its first tournament. The defender was an EV3 hybrid: the EV3 brick ran DC motors,
with a HiTechnic IR seeker and compass, faster colour sensors, and an Arduino Nano
kicker (a relay-driven solenoid fired by an ultrasonic capture sensor). The EV3
brick has only four motor ports and its own colour sensors were slow to catch the
line, hence the Nano kicker and the faster colour sensors; the defender stayed on the
EV3 because our IR board was still in testing.

[`RoboCup Nationals 2025-26`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Nationals%202025-26)
holds the defender's EV3 program and kicker sketch, the attacker's IR-ring code
([`Code/Nationals_IR_Code`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Nationals%202025-26/Code/Nationals_IR_Code)),
the 3D-printed parts, and the trophy and finals
[gallery](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Nationals%202025-26/Gallery).

## 2025-26: Regionals (India), Best Innovation Award

An EV3 robot with four omni wheels in a diamond. Colour sensors underneath kept it
off the white lines and out of the goal area, IR distance sensors on the sides
watched the walls, an IR seeker found the ball, and a compass kept it pointing the
right way. A separate Arduino ran the kicker: when its ultrasonic sensor saw the
ball, a gearmotor driven through a TB6612FNG swung forward, held and pulled back.

[`RoboCup Regionals 2025-26`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Regionals%202025-26)
holds the EV3 program, the kicker sketch and the 3D-printed parts.

## 2024-25: RoboCup 2025 (Salvador, Brazil), Top 20

Two LEGO EV3 robots in what was then the Soccer Lightweight league, built by hand
from EV3 and LEGO Technic parts. From that season's team description paper:

- **Attacker:** four EV3 large motors, one per omni wheel, for fast holonomic
  pursuit of the ball.
- **Defender:** three drive motors to move along the penalty box, and a kicker that
  stores energy in a rubber band, released by a timed motor rotation.
- **Sensors:** a HiTechnic IR Seeker V2 for the ball's direction (zones 1 to 9, 0 for
  no ball), a HiTechnic compass for heading, and EV3 ultrasonic sensors front and
  back that slow the robot down as it nears a wall.
- The robots did not talk to each other: each played its own role.

The same season the team was 3rd at both the Nationals and the Regionals in India.
[`RoboCup 2024-25`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%202024-25)
holds the team description paper and the EV3 program from Salvador.

## 2023-24

Best Innovation Award at the Regionals, which qualified the team for the Nationals,
and Best Robot Design Award at the Nationals in India, which qualified it for
Asia-Pacific. This season has no folder in the repository.

The 2024-25 team description paper lists the team's earlier events as the
RoboCupJunior Regionals (North India) in 2022, 2023 and 2024 and the Nationals
(India) in 2023 and 2024, all in Soccer Lightweight.
