// ============================================================================
//  kicker.h  -  the attacker's kicker: its timing and its state machine.
//
//  After CONFIRM_SAMPLES consecutive in-range pings the ball is CAPTURED;
//  updateKicker() then fires the solenoid for KICK_MS (gated by the aim, see
//  REQUIRE_GOAL_TO_KICK and goalAimReady() in the sketch) and rests it for
//  KICK_COOLDOWN_MS: K_IDLE -> K_KICKING -> K_COOLDOWN. A hard KICK_MAX_ON_MS
//  guard above the state machine force-releases the coil no matter what.
//
//  updateKicker() uses the sketch's kicker state (g_kick, g_kickTs,
//  g_solenoidOn, g_solenoidOnTs, g_captureHits) and its solenoidOn(),
//  solenoidOff() and goalAimReady(); the sketch includes this file after them.
//  tests/test_kicker.cpp includes it after stand-ins for them and checks the
//  timing on a simulated clock.
// ============================================================================
#ifndef ATTACKER_KICKER_H
#define ATTACKER_KICKER_H

#define   KICK_MS           500      // solenoid energised time per kick
#define   KICK_COOLDOWN_MS  1500     // forced gap AFTER a kick before the next
#define   CONFIRM_SAMPLES   2        // consecutive in-range pings before firing
#define   KICK_MAX_ON_MS    600      // HARD safety: coil may NEVER be on longer than this

// Non-blocking kicker - UNCHANGED except the goalAimReady() gate on the K_IDLE
// transition. KICK_MAX_ON_MS hard cutoff, pulse, cooldown all as before.
void updateKicker() {
  unsigned long now = millis();

  if (g_solenoidOn && (now - g_solenoidOnTs) >= KICK_MAX_ON_MS) {
    solenoidOff();
    g_kickTs = now;
    g_kick   = K_COOLDOWN;
    Serial.println("!! kicker MAX_ON cutoff");
  }

  switch (g_kick) {
    case K_IDLE:
      solenoidOff();
      if (g_captureHits >= CONFIRM_SAMPLES && goalAimReady()) {
        solenoidOn();
        g_kickTs = now;
        g_kick   = K_KICKING;
      }
      break;
    case K_KICKING:
      if (now - g_kickTs >= KICK_MS) {
        solenoidOff();
        g_kickTs = now;
        g_kick   = K_COOLDOWN;
      }
      break;
    case K_COOLDOWN:
      solenoidOff();
      if (now - g_kickTs >= KICK_COOLDOWN_MS) {
        g_captureHits = 0;
        g_kick = K_IDLE;
      }
      break;
  }
}

#endif // ATTACKER_KICKER_H
