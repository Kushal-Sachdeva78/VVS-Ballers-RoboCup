// Known-answer tests for the attacker's kicker timing: updateKicker() and its
// constants in Attacker/Attacker_Chase_Aim_Kick_Line/kicker.h, run on a
// simulated millisecond clock.
//
// The file supplies what the sketch keeps above that function: millis(), the
// kicker state, the capture count, the aim gate and the coil. solenoidOn() and
// solenoidOff() do what the sketch's do, without the relay pin: solenoidOn()
// stamps the time on the OFF -> ON edge, which the KICK_MAX_ON_MS cutoff
// measures from.
#include <doctest/doctest.h>

#include <stdint.h>

namespace {

unsigned long nowMs = 0;
unsigned long millis() { return nowMs; }

struct {
  int  lines = 0;
  void println(const char *) { lines++; }
} Serial;   // counts the "!! kicker MAX_ON cutoff" messages

enum KickState { K_IDLE = 0, K_KICKING, K_COOLDOWN };
KickState     g_kick = K_IDLE;
unsigned long g_kickTs = 0;
bool          g_solenoidOn = false;
unsigned long g_solenoidOnTs = 0;
uint8_t       g_captureHits = 0;
bool          aimReady = true;

bool goalAimReady() { return aimReady; }
void solenoidOn() {
  if (!g_solenoidOn) {
    g_solenoidOn = true;
    g_solenoidOnTs = millis();
  }
}
void solenoidOff() { g_solenoidOn = false; }

#include "Attacker/Attacker_Chase_Aim_Kick_Line/kicker.h"

void reset() {
  nowMs = 0;
  g_kick = K_IDLE;
  g_kickTs = 0;
  g_solenoidOn = false;
  g_solenoidOnTs = 0;
  g_captureHits = 0;
  aimReady = true;
  Serial.lines = 0;
}

// One pass of the sketch's loop() at time t, as far as the kicker is concerned.
void at(unsigned long t) {
  nowMs = t;
  updateKicker();
}

}   // namespace

TEST_CASE("attacker kicker: the timing constants") {
  CHECK(KICK_MS == 500);
  CHECK(KICK_COOLDOWN_MS == 1500);
  CHECK(CONFIRM_SAMPLES == 2);
  CHECK(KICK_MAX_ON_MS == 600);
}

TEST_CASE("attacker kicker: fires once the ball is captured on CONFIRM_SAMPLES pings") {
  reset();
  g_captureHits = 1;
  at(1000);
  CHECK(g_kick == K_IDLE);
  CHECK_FALSE(g_solenoidOn);

  g_captureHits = 2;
  at(1010);
  CHECK(g_kick == K_KICKING);
  CHECK(g_solenoidOn);
  CHECK(g_kickTs == 1010);
}

TEST_CASE("attacker kicker: no kick until the aim is ready") {
  reset();
  g_captureHits = 5;
  aimReady = false;   // goal not seen, or the open corner not yet lined up
  for (unsigned long t = 0; t <= 3000; t += 10) at(t);
  CHECK(g_kick == K_IDLE);
  CHECK_FALSE(g_solenoidOn);

  aimReady = true;
  at(3010);
  CHECK(g_solenoidOn);
}

TEST_CASE("attacker kicker: the coil is on for KICK_MS, then rests for KICK_COOLDOWN_MS") {
  reset();
  g_captureHits = 2;
  at(1000);
  REQUIRE(g_solenoidOn);

  at(1499);
  CHECK(g_solenoidOn);
  CHECK(g_kick == K_KICKING);
  at(1500);   // 500 ms on
  CHECK_FALSE(g_solenoidOn);
  CHECK(g_kick == K_COOLDOWN);
  CHECK(g_kickTs == 1500);

  g_captureHits = 2;   // the ball is still in the mouth: no second kick while resting
  at(2999);
  CHECK(g_kick == K_COOLDOWN);
  CHECK_FALSE(g_solenoidOn);
  at(3000);   // 1500 ms rest
  CHECK(g_kick == K_IDLE);
  CHECK(g_captureHits == 0);   // the capture has to be confirmed again
  at(3001);
  CHECK_FALSE(g_solenoidOn);

  g_captureHits = 2;
  at(3060);
  CHECK(g_solenoidOn);
  CHECK(g_kickTs == 3060);
  CHECK(Serial.lines == 0);   // a normal kick never reaches the hard cutoff
}

TEST_CASE("attacker kicker: the hard cutoff counts from when the coil came on") {
  // The coil came on at t = 0 but the pulse timer reads t = 200, standing in for
  // any fault that keeps the state machine in K_KICKING. The pulse alone would
  // end at 700 ms; the KICK_MAX_ON_MS cutoff ends it at 600 ms.
  reset();
  solenoidOn();
  g_kick = K_KICKING;
  g_kickTs = 200;

  at(599);
  CHECK(g_solenoidOn);
  CHECK(Serial.lines == 0);
  at(600);
  CHECK_FALSE(g_solenoidOn);
  CHECK(g_kick == K_COOLDOWN);
  CHECK(g_kickTs == 600);
  CHECK(Serial.lines == 1);
}
