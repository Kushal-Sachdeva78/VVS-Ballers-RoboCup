# Power board

The Power board turns one 12 V LiPo battery into every rail the robot uses: the
switched 12 V for the motors, 5 V and 3.3 V for the boards, and 48 V for the
solenoid kicker. It has no microcontroller: three off-the-shelf converter modules
sit on pins soldered into its pads, and screw terminals and pin headers carry the
rails out to the rest of the robot.

| File | Where |
|---|---|
| KiCad project | [`PCB/Power/`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/tree/main/RoboCup%20Internationals%202025-26/PCB/Power) (`Power_PCB`) |
| View in the browser | [schematic](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_sch) · [board](https://kicanvas.org/?github=https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.kicad_pcb) (KiCanvas) |
| Schematic PDF | [Power_PCB.pdf](../schematics/Power_PCB.pdf) |
| Interactive BOM | [Power_PCB.html](../ibom/Power_PCB.html) |
| Wiring, in plain language | [`PCB/Wiring/Power_PCB.pdf`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Power_PCB.pdf) |
| 3D model | [`Power_PCB.step`](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Power/Power_PCB.step) |
| Firmware | none |

## What is on it

| Reference | Part | What it does |
|---|---|---|
| 12_IN1 | screw terminal | battery input |
| F1 | blade-fuse holder | fuse in the battery's positive lead |
| SW1 | main power switch | switches the fused positive lead; everything after it is the switched 12 V |
| Step_Down_IN_5V1, Step_Down_OUT_5V1 and their GND pads | pins for the 5 V step-down (buck) module | makes the 5 V rail from the switched 12 V |
| Step_Down_IN_3.3V1, Step_Down_OUT_3.3V1 and their GND pads | pins for the 3.3 V step-down (buck) module | makes the 3.3 V rail from the switched 12 V |
| Step_Up_IN1, Step_Up_OUT1 and their GND pads | pins for the step-up (boost) module | makes the solenoid supply from the switched 12 V |
| 12_Out1 to 12_Out4 | screw terminals | switched 12 V out |
| 5V_Out1 to 5V_Out5 | 2-pin headers, one each for the IR, line, main and ultrasonic boards and the camera | 5 V out |
| 3.3V_Out1 to 3.3V_Out3 | 2-pin headers | 3.3 V out |
| 24V_Out1 | screw terminal | the boost module's output: 48 V for the solenoid (see below) |
| Battery_Capacity | 2-pin header | the battery-capacity indicator, on the switched 12 V |
| C1 to C4 | bulk capacitors | |

Ground is common to every output and every board.

### The `24V_Out1` label

The step-up converter's output terminal is labelled `24V_Out1` on the silkscreen.
That label is from the first plan, a 24 V supply for the solenoid kicker. The
solenoid later ran at 48 V from a stronger boost converter. The board files stay as
fabricated, so the label stays too.

## Photos

![Power board layout in KiCad](../media/Electronics/Power_PCB.png)

*Power board layout in KiCad.*

![Power board schematic](../media/Electronics/Power_Schematic.png)

*The schematic. The [PDF](../schematics/Power_PCB.pdf) is the readable copy.*

![Power board 3D model in Fusion 360](../media/Electronics/Power_PCB_3D_Model.png)

*The Power board's 3D model in Fusion 360.*

![The boost module on the Power board](../media/Electronics/Power_PCB_Assembled.jpg){ width="49%" }
![A screw terminal, bulk capacitors and converter modules on the Power board](../media/Electronics/Power_PCB_Photo.jpg){ width="49%" }

*In the robot: the boost module on its `Step_Up` pads, with its multi-turn trimmer
(left); a screw terminal, bulk capacitors and the converter modules (right).*

## Bring-up checklist

Written from the Power wiring PDF and the
[PCB README](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/README.md).
Bring this board up on its own, before any other board is connected.

- [ ] Check the board against the
      [wiring PDF](https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob/main/RoboCup%20Internationals%202025-26/PCB/Wiring/Power_PCB.pdf)
      and the [interactive BOM](../ibom/Power_PCB.html).
- [ ] Battery: the fuse and the main switch are in the positive lead only, and the
      battery's negative goes straight to the ground bus. Check the polarity at
      `12_IN1` before connecting the battery.
- [ ] Fit the bulk capacitors the wiring PDF gives, right after each converter
      output: 470 µF to 1000 µF on 5 V and on 3.3 V; 100 µF to 470 µF rated 63 V or
      more on the 48 V output; 1000 µF to 2200 µF rated 25 V or more across the
      switched 12 V, near the 12 V output.
- [ ] Before plugging in any board, power up with no load and measure every output:
      12 V at `12_Out1` to `12_Out4`, 5 V at `5V_Out1` to `5V_Out5`, 3.3 V at
      `3.3V_Out1` to `3.3V_Out3`, and the boost output at `24V_Out1`. The modules in
      the photos have trimmers; set each output before connecting anything to it.
- [ ] The boost output must not exceed 48 V: the rules cap robot power at 48 V DC.
- [ ] Check that the battery-capacity indicator turns off with the main switch: it is
      wired after the switch and before the converters, so it reads the switched
      battery voltage.
- [ ] Then connect the boards one at a time: 5 V to the main, IR, line and
      ultrasonic boards and the camera; 3.3 V to the main, IR and line boards;
      12 V to the motor drivers; 48 V to the solenoid through the relay on the main
      board.
