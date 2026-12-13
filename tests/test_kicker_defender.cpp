// Known-answer tests for the defender's clearing-kick timing: updateKicker()
// and its constants in Defender/Defender_Full/kicker.h, run on a simulated
// millisecond clock. The file supplies what the sketch keeps above that
// function: millis(), the kicker state, the capture zone and the coil.
#include <doctest/doctest.h>

namespace {

unsigned long nowMs = 0;
unsigned long millis() { return nowMs; }

enum KickState { K_READY = 0, K_ARMING, K_FIRING, K_COOLDOWN };
KickState     g_kick = K_READY;
unsigned long g_kickTs = 0;
bool          coilOn = false;
bool          ballInZone = false;

void solenoidOn() { coilOn = true; }
void solenoidOff() { coilOn = false; }
bool ballInCaptureZone() { return ballInZone; }

#include "Defender/Defender_Full/kicker.h"

void reset() {
  nowMs = 0;
  g_kick = K_READY;
  g_kickTs = 0;
  coilOn = false;
  ballInZone = false;
}

// One pass of the sketch's loop() at time t, as far as the kicker is concerned.
void at(unsigned long t) {
  nowMs = t;
  updateKicker();
}

}   // namespace

TEST_CASE("defender kicker: the timing constants") {
  CHECK(KICK_DELAY_MS == 250);
  CHECK(KICK_MS == 100);
  CHECK(KICK_COOLDOWN_MS == 2000);
}

TEST_CASE("defender kicker: arms when the ball arrives and fires KICK_DELAY_MS later") {
  reset();
  at(1000);
  CHECK(g_kick == K_READY);   // no ball yet

  ballInZone = true;
  at(1000);
  CHECK(g_kick == K_ARMING);
  CHECK_FALSE(coilOn);
  at(1249);
  CHECK(g_kick == K_ARMING);
  CHECK_FALSE(coilOn);
  at(1250);   // 250 ms after the ball arrived
  CHECK(g_kick == K_FIRING);
  CHECK(coilOn);
}

TEST_CASE("defender kicker: the coil is on for KICK_MS, then rests for KICK_COOLDOWN_MS") {
  reset();
  ballInZone = true;
  at(0);
  at(250);
  REQUIRE(coilOn);

  at(300);
  CHECK(coilOn);
  at(349);
  CHECK(coilOn);
  at(350);   // 100 ms on
  CHECK_FALSE(coilOn);
  CHECK(g_kick == K_COOLDOWN);

  at(2349);   // the ball is still there: no new kick while resting
  CHECK(g_kick == K_COOLDOWN);
  CHECK_FALSE(coilOn);
  at(2350);   // 2000 ms rest
  CHECK(g_kick == K_READY);
  at(2351);
  CHECK(g_kick == K_ARMING);
  at(2601);
  CHECK(coilOn);   // the next kick, 250 ms after arming again
}

TEST_CASE("defender kicker: once armed, it fires even if the ball has gone") {
  reset();
  ballInZone = true;
  at(0);
  REQUIRE(g_kick == K_ARMING);
  ballInZone = false;
  at(250);
  CHECK(coilOn);
}
