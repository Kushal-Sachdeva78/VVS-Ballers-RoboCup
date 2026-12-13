// ============================================================================
//  wrap180.h  -  fold an angle in degrees into the range -180 .. +180.
//
//  The heading PID's error is wrap180(heading - setpoint), so the robot always
//  turns the short way round; the attacker also uses it to aim at the open
//  corner and to compare the camera's and the IR ring's ball bearings. Whole
//  turns of 360 degrees are added or taken away until the angle is in range;
//  +180 and -180 themselves are left as they are.
//
//  wrap180() is an ordinary function, not an inline one, as it was in the
//  sketches, so a program includes this file in one source file only.
//  Master copy: Firmware/Shared/wrap180.h; the copies beside the sketches are
//  kept identical as described in crc8.h. tests/test_wrap180.cpp checks it.
// ============================================================================
#ifndef WRAP180_H
#define WRAP180_H

float wrap180(float a) {
  while (a > 180) a -= 360;
  while (a < -180) a += 360;
  return a;
}

#endif   // WRAP180_H
