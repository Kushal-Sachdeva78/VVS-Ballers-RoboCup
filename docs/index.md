# VVS Ballers: RoboCupJunior Soccer

![The two Internationals 2025-26 robots facing each other over the IR ball](media/Robots/Both_Robots.jpg)

Two autonomous robots, an attacker and a defender (goalkeeper), for the
**RoboCupJunior Soccer Infrared** league (formerly Lightweight). They chase an
infrared-emitting ball, kick with a solenoid, and stay inside the field using a
line-sensor ring backed up by ultrasonic ranging. The attacker finds the goal with a
camera. A team of
two designed, wired and programmed both robots around five custom boards, with a
Teensy 4.1 on the main board, and they finished in the **top 10 at RoboCup 2026 in
Incheon**.

[Source on GitHub](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup){ .md-button .md-button--primary }
[How it is built](architecture.md){ .md-button }
[Build one](build-guide.md){ .md-button }

## Results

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

The robots of each season are on the [season history](history.md) page.

## The two robots

![Robot 1, overall view](media/Robots/Robot_1_Overall_View.jpg){ width="49%" }
![Robot 2, overall view](media/Robots/Robot_2_Overall_View.jpg){ width="49%" }

Both robots share one electronics stack and one chassis. Their main boards run the
same firmware, `RobotMain`, which holds both roles; each robot is given a base role
when it is flashed (see [Firmware](firmware.md#role-switching-robotlink)).

| | Attacker | Defender (goalkeeper) |
|---|---|---|
| Job | Win the ball, aim, and shoot the open corner | Hold the goal mouth and clear the ball |
| Role code | `Attacker_Chase_Aim_Kick_Line` | `Defender_Full` |
| Ball | IR ring (16 receivers), with the camera as a short-range cross-check | IR ring |
| Staying in bounds | Escapes a side only when the line ring **and** the ultrasonics agree | Line ring keeps it on the edge of the goal area ("the D"); the back ultrasonic holds its distance from the goal |
| Goal and aim | OpenMV camera gives the bearing of the open corner | No camera |
| Kicker | 48 V solenoid, fired only once the ball is held and the open corner is ahead | Short clearing kick |

How each of these works is on the [Architecture](architecture.md) and
[Firmware](firmware.md) pages; the [Test results](test-results.md) page has what we
measured.

## In the repository

| Folder | What is in it |
|---|---|
| [`Firmware`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Firmware) | the code for every board and the camera |
| [`PCB`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB) | the five KiCad projects with their Gerbers, the wiring PDFs and the fabrication zips |
| [`CAD`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/CAD) | the Fusion 360 sources and the print files |
| [`Docs`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Docs) | the technical write-up, the bill of materials, the block diagram and the photos |
| [`Legacy`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/Legacy) | earlier designs, kept for their history |
| [`tools`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/tools) | the scripts behind the build, board, BOM and documentation checks |

The first five are in the season folder,
[`RoboCup Internationals 2025-26`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26);
the earlier seasons have folders of their own ([Season history](history.md)).

## Team

| Member | Roles |
|---|---|
| **Kushal Sachdeva** (Team Leader) | Electronics, firmware and CAD |
| **Darsh Goel** | Mechanical: assembled both robots, set the sensor positions, helped design the omni wheels |
| **Aaryan Singhania** (until Nationals) | Base CAD for our Nationals robot, which the 2026 chassis starts from |

Region: **India** · League: **RoboCupJunior Soccer Infrared**

![Team VVS Ballers with the two robots](media/Team/Team_Photo.jpg){ width="70%" }

## Press

- [Two Students, Two Self-Built Robots, And A 9th-Place Finish At The Robot "World Cup"](https://www.republicworld.com/sports/two-students-two-self-built-robots-and-a-ninth-place-finish-at-the-robot-world-cup-2026-07-14-132303)
  (Republic World, July 2026)
- "Indian students secure a top-10 finish at RoboCup" (The Times of India, Delhi Times,
  26 July 2026, page 9)
- [Team Instagram](https://www.instagram.com/vvs_ballers): robot builds, competition
  footage and event coverage

![Delhi Times, 26 July 2026, page 9: Indian students secure a top-10 finish at RoboCup](media/Press/Delhi_Times_2026-07-26.webp){ width="420" }

*Clipping © The Times of India.*

## Sponsors

Our thanks to **Amazon · DLF · Havells · OpenMV · Magnum Ventures · Budtree
Management**, and to our mentors, school, and the RoboCup Junior community for their
support.

## Licences

The firmware and scripts are under the MIT License, the hardware (KiCad projects,
CAD and print files) under the CERN-OHL-S-2.0, and the documentation, photos and
videos under CC BY 4.0. Third-party part models in the repository are not covered.
The [Licences section of the README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup#licences)
says which licence covers which file.
