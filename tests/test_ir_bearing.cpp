// Known-answer tests for the IR ring's bearing: the geometry and bearing maths
// in IR_Ball_Sensor/Code2_Calibrated/ir_bearing.h, and IRSensor::update() as a
// whole (IRSensor.cpp, built for the PC with tests/shim/Arduino.h in place of
// the ADC). update() turns the 16 readings into intensities with this board's
// calibration, damps a lone lit channel, takes the intensity-weighted vector
// sum of every lit channel and smooths it.
//
// The expected bearings were worked out by hand from the channel angles, e.g.
// channels 15 and 0 equally lit -> half-way between 0 and 22.5 = 11.25 degrees.
#include <doctest/doctest.h>

#include "IR_Ball_Sensor/Code2_Calibrated/IRSensor.h"
#include "IR_Ball_Sensor/Code2_Calibrated/ir_bearing.h"

namespace {

// Equal to within 1e-5 of (100 + the angle): 0.001 degrees at 0, 0.003 at 180.
// The firmware works in float.
doctest::Approx deg(double d) { return doctest::Approx(d).epsilon(1e-5).scale(100.0); }

// Every channel at its no-ball baseline: intensity 0 all round.
void noBall() {
  for (uint8_t ch = 0; ch < NUM_SENSORS; ch++) fakeAdc[IR_PIN[ch]] = IR_baseline[ch];
}

// Set channel ch's reading so that IRSensor computes exactly this intensity,
// (int)((baseline - reading) * gain) with this board's calibration. A gain above
// 1 skips some intensities (channel 0's 1.020 jumps from 49 to 51), so the tests
// use values every channel can reach.
void light(uint8_t ch, int intensity) {
  for (int drop = 0; drop <= (int)IR_baseline[ch]; drop++) {
    if ((int)(drop * IR_gain[ch]) == intensity) {
      fakeAdc[IR_PIN[ch]] = (uint16_t)(IR_baseline[ch] - drop);
      return;
    }
  }
  FAIL("no reading gives that intensity");
}

// The bearing after one update() of a fresh sensor (the first lock is not smoothed).
float firstBearing(IRSensor &ir) {
  ir.begin();
  ir.update();
  return ir.angle();
}

}   // namespace

TEST_CASE("ir bearing: the ring layout in config.h") {
  CHECK(NUM_SENSORS == 16);
  CHECK(FRONT_CHANNEL == 15);
  CHECK(DIRECTION_SIGN == 1);
  CHECK(SENSOR_SPACING_DEG == 22.5f);
}

TEST_CASE("ir bearing: channel angles, 0 = front, clockwise positive, in (-180, 180]") {
  const float expected[16] = { 22.5f,   45.0f,   67.5f,   90.0f,  112.5f, 135.0f, 157.5f, 180.0f,
                               -157.5f, -135.0f, -112.5f, -90.0f, -67.5f, -45.0f, -22.5f, 0.0f };
  for (uint8_t ch = 0; ch < 16; ch++) {
    CAPTURE(int(ch));
    CHECK(irChannelAngle(ch) == expected[ch]);   // exact in float
  }
}

TEST_CASE("ir bearing: the direction of a vector") {
  CHECK(irBearingDeg(0.0f, 1.0f) == deg(0.0));
  CHECK(irBearingDeg(1.0f, 0.0f) == deg(90.0));
  CHECK(irBearingDeg(-1.0f, 0.0f) == deg(-90.0));
  CHECK(irBearingDeg(0.0f, -1.0f) == deg(180.0));
  CHECK(irBearingDeg(2.0f, 2.0f) == deg(45.0));
  CHECK(irBearingDeg(-3.0f, -3.0f) == deg(-135.0));
}

TEST_CASE("ir sensor: no ball, no detection") {
  IRSensor ir;
  noBall();
  ir.begin();
  ir.update();
  CHECK_FALSE(ir.detected());
  CHECK(ir.peakIntensity() == 0);
}

TEST_CASE("ir sensor: a ball on a channel's axis reads that channel's angle") {
  IRSensor ir;
  noBall();
  light(14, 100);
  light(15, 200);
  light(0, 100);
  CHECK(firstBearing(ir) == deg(0.0));   // straight ahead
  CHECK(ir.detected());
  CHECK(ir.peakChannel() == 15);
  CHECK(ir.peakIntensity() == 200);

  IRSensor ir2;
  noBall();
  light(3, 80);
  light(4, 160);
  light(5, 80);
  CHECK(firstBearing(ir2) == deg(112.5));   // channel 4
}

TEST_CASE("ir sensor: two equal channels read half-way between them") {
  IRSensor ir;
  noBall();
  light(15, 150);
  light(0, 150);
  CHECK(firstBearing(ir) == deg(11.25));
}

TEST_CASE("ir sensor: the vector sum is continuous across the +/-180 wrap") {
  // Channels 7 (180) and 8 (-157.5): half-way is -168.75. Averaging the two
  // angles as plain numbers would give 11.25, the opposite side of the ring.
  IRSensor ir;
  noBall();
  light(7, 150);
  light(8, 150);
  CHECK(firstBearing(ir) == deg(-168.75));
}

TEST_CASE("ir sensor: a stronger channel pulls the bearing towards it") {
  // atan2(100 sin 22.5, 300 + 100 cos 22.5) = 5.5703 degrees
  IRSensor ir;
  noBall();
  light(15, 300);
  light(0, 100);
  CHECK(firstBearing(ir) == deg(5.570258));
}

TEST_CASE("ir sensor: a lone lit channel keeps SPURIOUS_DAMP of its intensity") {
  // Channel 4 alone at 300: both neighbours are dark, so it is taken for a
  // reflection and damped to 300 * 0.25 = 75.
  CHECK(SPURIOUS_DAMP == 0.25f);
  IRSensor ir;
  noBall();
  light(4, 300);
  ir.begin();
  ir.update();
  CHECK(ir.intensity(4) == 75);
  CHECK(ir.peakIntensity() == 75);
}

TEST_CASE("ir sensor: the lone-channel guard cuts the pull of a reflection") {
  // The ball lights channels 15 and 0 equally (11.25 degrees) and a reflection
  // lights channel 4 alone at 300. Undamped the bearing would be 70.24 degrees;
  // with channel 4 damped to 75 it is 29.68 degrees.
  IRSensor ir;
  noBall();
  light(15, 120);
  light(0, 120);
  light(4, 300);
  CHECK(firstBearing(ir) == deg(29.678719));
  CHECK(ir.intensity(15) == 120);   // channels with a lit neighbour keep their intensity
  CHECK(ir.intensity(0) == 120);
}

TEST_CASE("ir sensor: readings at or below NOISE_FLOOR count as dark") {
  CHECK(NOISE_FLOOR == 12);
  IRSensor ir;
  noBall();
  light(15, 12);
  light(0, 13);
  ir.begin();
  ir.update();
  CHECK(ir.intensity(15) == 0);
  CHECK(ir.intensity(0) == 3);   // now a lone channel: 13 * 0.25, truncated
}

TEST_CASE("ir sensor: detection hysteresis, on at 60 and off below 35") {
  CHECK(DETECT_ON_INTENSITY == 60);
  CHECK(DETECT_OFF_INTENSITY == 35);
  IRSensor ir;
  ir.begin();

  noBall();
  light(15, 59);
  light(0, 40);
  ir.update();
  CHECK_FALSE(ir.detected());   // 59 is not enough to assert

  light(15, 60);
  ir.update();
  CHECK(ir.detected());

  light(15, 35);
  light(0, 30);
  ir.update();
  CHECK(ir.detected());   // still held at 35

  light(15, 34);
  ir.update();
  CHECK_FALSE(ir.detected());   // released below 35
}

TEST_CASE("ir sensor: after the first lock the vector is smoothed (alpha 0.45)") {
  // First update: ball straight ahead, a vector of length 384.78 along 0
  // degrees. Second: the same pattern turned to 90 degrees. The smoothed vector
  // is 0.55 of the first plus 0.45 of the second: atan2(0.45, 0.55) = 39.2894.
  CHECK(VECTOR_EWMA_ALPHA == 0.45f);
  IRSensor ir;
  noBall();
  light(14, 100);
  light(15, 200);
  light(0, 100);
  REQUIRE(firstBearing(ir) == deg(0.0));

  noBall();
  light(2, 100);
  light(3, 200);
  light(4, 100);
  ir.update();
  CHECK(ir.angle() == deg(39.289407));
}
