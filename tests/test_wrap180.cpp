// Known-answer tests for wrap180() (Firmware/Shared/wrap180.h), which folds an
// angle into -180 .. 180 for the heading PID and the attacker's aim. Every value
// here is exact in float, so the checks compare for equality.
#include <doctest/doctest.h>

#include "Shared/wrap180.h"

TEST_CASE("wrap180: an angle already in range is unchanged") {
  CHECK(wrap180(0.0f) == 0.0f);
  CHECK(wrap180(90.0f) == 90.0f);
  CHECK(wrap180(-45.5f) == -45.5f);
  CHECK(wrap180(179.5f) == 179.5f);
  CHECK(wrap180(180.0f) == 180.0f);   // both ends of the range are kept as they are
  CHECK(wrap180(-180.0f) == -180.0f);
}

TEST_CASE("wrap180: whole turns are added or taken away") {
  CHECK(wrap180(180.5f) == -179.5f);
  CHECK(wrap180(-180.5f) == 179.5f);
  CHECK(wrap180(270.0f) == -90.0f);
  CHECK(wrap180(-270.0f) == 90.0f);
  CHECK(wrap180(360.0f) == 0.0f);
  CHECK(wrap180(540.0f) == 180.0f);
  CHECK(wrap180(-540.0f) == -180.0f);
  CHECK(wrap180(725.0f) == 5.0f);
  CHECK(wrap180(-725.0f) == -5.0f);
  CHECK(wrap180(1080.0f) == 0.0f);
}

TEST_CASE("wrap180: the heading error turns the short way round") {
  // The heading PID's error is wrap180(heading - setpoint).
  CHECK(wrap180(350.0f - 10.0f) == -20.0f);   // facing 350, want 10: 20 degrees one way
  CHECK(wrap180(10.0f - 350.0f) == 20.0f);    // and back
  CHECK(wrap180(200.0f - 0.0f) == -160.0f);
}

TEST_CASE("wrap180: every result is in range and whole turns from the input") {
  int bad = 0;
  for (int half = -2160; half <= 2160; half++) {   // -1080 .. 1080 degrees in 0.5 steps
    float a = half * 0.5f;
    float w = wrap180(a);
    float turns = (a - w) / 360.0f;
    if (w < -180.0f || w > 180.0f || turns != (float)(int)turns) bad++;
  }
  CHECK(bad == 0);
}
