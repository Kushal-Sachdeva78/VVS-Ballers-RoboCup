// ============================================================================
//  directions.h  -  the attacker's direction conventions: the drive sectors,
//  the ultrasonic side indices and the line-ring mask bits, in one place so
//  that the sketch and the host tests (tests/test_boundary.cpp) use the same
//  values.
// ============================================================================
#ifndef DIRECTIONS_H
#define DIRECTIONS_H

// Drive sectors: the rows of moveSign[sector][motor] in the sketch.
enum Sector { S_FWD = 0, S_RIGHT = 1, S_LEFT = 2, S_BACK = 3, S_NONE = 4 };

// Ultrasonic side index into us.mm[] and us.status[]: this robot's real
// orientation B,L,F,R. The ultrasonic board sends its sensors in its own order
// F,R,B,L and is mounted turned 180 degrees.
enum { US_BACK = 0, US_LEFT = 1, US_FRONT = 2, US_RIGHT = 3 };

// QTR board -> robot direction (CONFIRMED). Bit positions MUST match the encoder.
enum { LN_RIGHT_BIT = 0, LN_FRONT_BIT = 1, LN_LEFT_BIT = 2, LN_BACK_BIT = 3 };

#endif   // DIRECTIONS_H
