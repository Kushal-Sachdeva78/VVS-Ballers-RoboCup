// ============================================================================
//  ir_bearing.h  -  the IR ring's geometry and bearing maths (no I/O, no state).
//
//  IRSensor::update() turns the 16 channel intensities into the ball bearing
//  with an intensity-weighted vector sum: each lit channel adds a vector that
//  points at the channel's own angle, irChannelAngle(), and is as long as its
//  intensity; the bearing is the direction of the sum, irBearingDeg(). Summing
//  vectors is smooth across the +/-180 degree wrap and uses every lit sensor,
//  not just the strongest one.
//
//  tests/test_ir_bearing.cpp checks both functions, and IRSensor::update() as
//  a whole with simulated ADC readings.
// ============================================================================
#ifndef IR_BEARING_H
#define IR_BEARING_H
#include <math.h>
#include "config.h"   // FRONT_CHANNEL, DIRECTION_SIGN, SENSOR_SPACING_DEG; PI comes with Arduino.h

// Board-frame angle of channel ch in degrees, wrapped to (-180, 180]:
// FRONT_CHANNEL is 0 and neighbouring channels are SENSOR_SPACING_DEG apart.
static inline float irChannelAngle(uint8_t ch)
{
  float a = (float)((int)ch - FRONT_CHANNEL) * DIRECTION_SIGN * SENSOR_SPACING_DEG;
  while (a >   180.0f) a -= 360.0f;
  while (a <= -180.0f) a += 360.0f;
  return a;
}

// Direction of the vector (sumSin, sumCos) in degrees: 0 = front, -180 .. 180.
static inline float irBearingDeg(float sumSin, float sumCos)
{
  return atan2f(sumSin, sumCos) * 180.0f / PI;
}

#endif // IR_BEARING_H
