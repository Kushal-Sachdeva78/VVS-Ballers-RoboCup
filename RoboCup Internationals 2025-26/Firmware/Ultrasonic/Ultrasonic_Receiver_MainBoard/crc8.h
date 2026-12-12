// ============================================================================
//  crc8.h  -  the CRC-8 that guards the wired links between the boards.
//
//  Polynomial 0x07, initial value 0x00, no reflection, no final XOR: the
//  parameters catalogued as CRC-8/SMBUS, whose check value (the CRC of the
//  ASCII bytes "123456789") is 0xF4. The ultrasonic and line boards append it
//  to every frame they send, Goal_Cam.py does the same in Python for the camera
//  frame, and the main board recomputes it over the same bytes and drops any
//  frame whose CRC does not match.
//
//  Master copy: Firmware/Shared/crc8.h. A sketch can only include files from
//  its own folder, so every sketch that sends or checks a frame carries an
//  identical copy. Edit the master, then run  python tools/sync_robotmain.py ;
//  its --check (part of the firmware build check) fails if a copy differs.
//  tests/test_crc8.cpp checks the function against known answers on a PC.
// ============================================================================
#ifndef CRC8_H
#define CRC8_H
#include <stdint.h>

static uint8_t crc8(const uint8_t *d, uint8_t n) {
  uint8_t c = 0x00;
  while (n--) {
    c ^= *d++;
    for (uint8_t b = 0; b < 8; b++)
      c = (c & 0x80) ? (uint8_t)((c << 1) ^ 0x07) : (uint8_t)(c << 1);
  }
  return c;
}

#endif // CRC8_H
