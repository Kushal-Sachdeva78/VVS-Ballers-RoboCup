// Known-answer tests for the attacker's fused boundary decision,
// boundaryEscapeSector() in Attacker/Attacker_Chase_Aim_Kick_Line/boundary.h.
//
// The file supplies what the sketch keeps above that function, as plain data
// the tests set: the ultrasonic distances us.mm[] (this robot's order B,L,F,R
// from directions.h), the mask of the last line-ring frame, the line flags read
// from it the way the sketch reads them, and the two freshness checks. The cases
// use the raw numbers on the wires: us.mm[2] is the robot's front, and mask
// bit 1 is QTR2, the front line board.
#include <doctest/doctest.h>

#include <stdint.h>

#include "Attacker/Attacker_Chase_Aim_Kick_Line/directions.h"

namespace {

struct {
  uint16_t mm[4];
} us;
uint8_t lineMask = 0;
bool    usStale = false;
bool    lnStale = false;

bool ultrasonicStale() { return usStale; }
bool lineStale() { return lnStale; }
bool lineRight() { return (lineMask & (1 << LN_RIGHT_BIT)) != 0; }
bool lineFront() { return (lineMask & (1 << LN_FRONT_BIT)) != 0; }
bool lineLeft() { return (lineMask & (1 << LN_LEFT_BIT)) != 0; }
bool lineBack() { return (lineMask & (1 << LN_BACK_BIT)) != 0; }

#include "Attacker/Attacker_Chase_Aim_Kick_Line/boundary.h"

// Raw indices into us.mm[] and bits of the line mask, as on the wires.
constexpr int     MM_BACK = 0, MM_LEFT = 1, MM_FRONT = 2, MM_RIGHT = 3;
constexpr uint8_t QTR1_RIGHT = 0x01, QTR2_FRONT = 0x02, QTR3_LEFT = 0x04, QTR4_BACK = 0x08;

// Both links fresh, every wall at the ultrasonic board's far limit, no line seen.
void clearField() {
  for (uint16_t &mm : us.mm) mm = 2600;
  lineMask = 0;
  usStale = false;
  lnStale = false;
}

}   // namespace

TEST_CASE("boundary: the side indices and mask bits match the wire layout") {
  CHECK(US_BACK == MM_BACK);
  CHECK(US_LEFT == MM_LEFT);
  CHECK(US_FRONT == MM_FRONT);
  CHECK(US_RIGHT == MM_RIGHT);
  CHECK((1 << LN_RIGHT_BIT) == QTR1_RIGHT);
  CHECK((1 << LN_FRONT_BIT) == QTR2_FRONT);
  CHECK((1 << LN_LEFT_BIT) == QTR3_LEFT);
  CHECK((1 << LN_BACK_BIT) == QTR4_BACK);
}

TEST_CASE("boundary: wall and line on the same side -> drive away from it") {
  clearField();
  us.mm[MM_FRONT] = 250;
  lineMask = QTR2_FRONT;
  CHECK(boundaryEscapeSector() == S_BACK);

  clearField();
  us.mm[MM_BACK] = 250;
  lineMask = QTR4_BACK;
  CHECK(boundaryEscapeSector() == S_FWD);

  clearField();
  us.mm[MM_RIGHT] = 250;
  lineMask = QTR1_RIGHT;
  CHECK(boundaryEscapeSector() == S_LEFT);

  clearField();
  us.mm[MM_LEFT] = 250;
  lineMask = QTR3_LEFT;
  CHECK(boundaryEscapeSector() == S_RIGHT);
}

TEST_CASE("boundary: one sensor alone is not enough") {
  clearField();
  us.mm[MM_FRONT] = 100;   // wall close in front, but no line
  CHECK(boundaryEscapeSector() == S_NONE);

  clearField();
  lineMask = QTR2_FRONT;   // line in front, but the wall is far away
  CHECK(boundaryEscapeSector() == S_NONE);

  clearField();
  us.mm[MM_FRONT] = 100;   // wall in front, line on the right: different sides
  lineMask = QTR1_RIGHT;
  CHECK(boundaryEscapeSector() == S_NONE);
}

TEST_CASE("boundary: the wall must be closer than BOUNDARY_MM (300 mm)") {
  CHECK(BOUNDARY_MM == 300);
  clearField();
  lineMask = QTR2_FRONT;
  us.mm[MM_FRONT] = 299;
  CHECK(boundaryEscapeSector() == S_BACK);
  us.mm[MM_FRONT] = 300;   // strictly less than: 300 mm is not a boundary
  CHECK(boundaryEscapeSector() == S_NONE);
  us.mm[MM_FRONT] = 0;
  CHECK(boundaryEscapeSector() == S_BACK);
}

TEST_CASE("boundary: of several confirmed sides, flee the closest") {
  clearField();
  us.mm[MM_FRONT] = 250;
  us.mm[MM_RIGHT] = 120;
  lineMask = QTR2_FRONT | QTR1_RIGHT;
  CHECK(boundaryEscapeSector() == S_LEFT);   // the right-hand wall is closer

  clearField();
  us.mm[MM_BACK] = 90;
  us.mm[MM_LEFT] = 60;
  us.mm[MM_FRONT] = 40;   // closest of all, but the front board sees no line
  lineMask = QTR4_BACK | QTR3_LEFT;
  CHECK(boundaryEscapeSector() == S_RIGHT);
}

TEST_CASE("boundary: on a tie the side checked first wins (front, right, left, back)") {
  clearField();
  us.mm[MM_FRONT] = 200;
  us.mm[MM_RIGHT] = 200;
  lineMask = QTR2_FRONT | QTR1_RIGHT;
  CHECK(boundaryEscapeSector() == S_BACK);

  clearField();
  us.mm[MM_LEFT] = 150;
  us.mm[MM_BACK] = 150;
  lineMask = QTR3_LEFT | QTR4_BACK;
  CHECK(boundaryEscapeSector() == S_RIGHT);
}

TEST_CASE("boundary: no escape on stale data from either link") {
  clearField();
  us.mm[MM_FRONT] = 100;
  lineMask = QTR2_FRONT;
  REQUIRE(boundaryEscapeSector() == S_BACK);

  usStale = true;
  CHECK(boundaryEscapeSector() == S_NONE);
  usStale = false;
  lnStale = true;
  CHECK(boundaryEscapeSector() == S_NONE);
}
