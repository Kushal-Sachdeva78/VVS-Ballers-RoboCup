// ============================================================================
//  kicker.h  -  the defender's clearing kick: its timing and its state machine.
//
//  updateKicker() runs K_READY -> K_ARMING -> K_FIRING -> K_COOLDOWN: once the
//  ball is in the capture zone it waits KICK_DELAY_MS, holds the solenoid on
//  for KICK_MS, then rests it for KICK_COOLDOWN_MS before it can arm again.
//
//  updateKicker() uses the sketch's kicker state (g_kick, g_kickTs) and its
//  solenoidOn(), solenoidOff() and ballInCaptureZone(); the sketch includes
//  this file after them. tests/test_kicker_defender.cpp includes it after
//  stand-ins for them and checks the timing on a simulated clock.
// ============================================================================
#ifndef DEFENDER_KICKER_H
#define DEFENDER_KICKER_H

#define KICK_DELAY_MS    250    // from the ball reaching the capture zone to firing
#define KICK_MS          100    // solenoid energised time per kick
#define KICK_COOLDOWN_MS 2000   // rest after a kick before the kicker can arm again

void updateKicker() {
  unsigned long now = millis();
  switch (g_kick) {
    case K_READY:
      solenoidOff();
      if (ballInCaptureZone()) {
        g_kickTs = now;
        g_kick = K_ARMING;
      }
      break;
    case K_ARMING:
      solenoidOff();
      if (now - g_kickTs >= KICK_DELAY_MS) {
        solenoidOn();
        g_kickTs = now;
        g_kick = K_FIRING;
      }
      break;
    case K_FIRING:
      if (now - g_kickTs >= KICK_MS) {
        solenoidOff();
        g_kickTs = now;
        g_kick = K_COOLDOWN;
      } else solenoidOn();
      break;
    case K_COOLDOWN:
      solenoidOff();
      if (now - g_kickTs >= KICK_COOLDOWN_MS) g_kick = K_READY;
      break;
  }
}

#endif   // DEFENDER_KICKER_H
