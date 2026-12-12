// ============================================================================
//  boundary.h  -  FUSED FIELD-BOUNDARY ESCAPE  (replaces the old US-only
//  avoidanceSector).
//  A side is a BOUNDARY only when BOTH agree on it: that side's ultrasonic is
//  under BOUNDARY_MM AND that board's QTR sees the white line. Flee AWAY from it.
//  If more than one side qualifies, flee the CLOSEST (smallest US distance),
//  reusing the old "worst side" idea but only among line-confirmed sides; on a
//  tie the side checked first (front, right, left, back) wins.
//  Returns S_NONE if EITHER link is stale -- never act on data we cannot trust.
//  The CALLER debounces this over AVOID_CONFIRM passes.
//  Side mapping: US enum is B,L,F,R ; line flags are R,F,L,B (directions.h).
//
//  boundaryEscapeSector() reads the link state the sketch keeps: us.mm[], the
//  line flags lineFront() .. lineBack(), and the freshness checks
//  ultrasonicStale() and lineStale(). The sketch includes this file after them;
//  tests/test_boundary.cpp includes it after stand-ins for them, so the host
//  tests run this exact code.
// ============================================================================
#ifndef BOUNDARY_H
#define BOUNDARY_H

// A side counts as the FIELD BOUNDARY only when its ultrasonic is under this
// AND that board's QTR sees the white line (replaces the old US_AVOID_MM = 200).
const uint16_t BOUNDARY_MM = 300;

Sector boundaryEscapeSector() {
  if (ultrasonicStale() || lineStale()) return S_NONE;   // both links must be fresh

  int      fleeFrom = -1;          // US side index we are escaping (closest boundary)
  uint16_t bestMm = BOUNDARY_MM;   // also the "< BOUNDARY_MM" gate (strictly less)

  if (us.mm[US_FRONT] < bestMm && lineFront()) {
    bestMm = us.mm[US_FRONT];
    fleeFrom = US_FRONT;
  }
  if (us.mm[US_RIGHT] < bestMm && lineRight()) {
    bestMm = us.mm[US_RIGHT];
    fleeFrom = US_RIGHT;
  }
  if (us.mm[US_LEFT] < bestMm && lineLeft()) {
    bestMm = us.mm[US_LEFT];
    fleeFrom = US_LEFT;
  }
  if (us.mm[US_BACK] < bestMm && lineBack()) {
    bestMm = us.mm[US_BACK];
    fleeFrom = US_BACK;
  }

  switch (fleeFrom) {
    case US_FRONT: return S_BACK;   // boundary ahead  -> drive back
    case US_BACK: return S_FWD;     // boundary behind -> drive forward
    case US_RIGHT: return S_LEFT;   // boundary right  -> drive left
    case US_LEFT: return S_RIGHT;   // boundary left   -> drive right
    default: return S_NONE;         // no side has BOTH US-near AND line
  }
}

#endif   // BOUNDARY_H
