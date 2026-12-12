// Known-answer tests for crc8(), the CRC-8 on the wired links between the boards
// (Firmware/Shared/crc8.h; each sketch that sends or checks a frame carries an
// identical copy). The first value is the published CRC-8/SMBUS check value; the
// others were worked out with a separate, table-driven CRC-8 (poly 0x07).
#include <doctest/doctest.h>

#include <stdint.h>
#include <string.h>

#include <initializer_list>
#include <vector>

#include "Shared/crc8.h"

namespace {

// crc8() of the given bytes, as an int so that a failed check prints a number.
int crcOf(std::initializer_list<uint8_t> bytes) {
  std::vector<uint8_t> v(bytes);
  return crc8(v.data(), (uint8_t)v.size());
}

// Flip each bit of bytes [first, last] of a frame in turn and count how many of
// the damaged frames the receiver's CRC check would still accept.
int acceptedAfterOneBitError(const uint8_t *frame, int first, int last, int crcAt) {
  int accepted = 0;
  for (int i = first; i <= last; i++) {
    for (int bit = 0; bit < 8; bit++) {
      uint8_t bad[16];
      memcpy(bad, frame, (size_t)last + 1);
      bad[i] ^= (uint8_t)(1u << bit);
      if (crc8(&bad[first], (uint8_t)(crcAt - first)) == bad[crcAt]) accepted++;
    }
  }
  return accepted;
}

}   // namespace

TEST_CASE("crc8: the CRC-8/SMBUS check value") {
  const char *check = "123456789";
  CHECK(crc8((const uint8_t *)check, 9) == 0xF4);
}

TEST_CASE("crc8: short inputs") {
  CHECK(crcOf({}) == 0x00);   // no bytes: the initial value
  CHECK(crcOf({ 0x00 }) == 0x00);
  CHECK(crcOf({ 0x01 }) == 0x07);   // a single 1 bit gives the polynomial
  CHECK(crcOf({ 0x80 }) == 0x89);
  CHECK(crcOf({ 0xFF }) == 0xF3);
  CHECK(crcOf({ 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF }) == 0xF5);
}

TEST_CASE("crc8: a line-ring frame (Line -> Main, 9 bytes)") {
  // A5 5A | mask count[0..3] seq | crc8 over bytes 2..7. Mask bit 1 is QTR2, the
  // front board, which sees the line on 3 channels; this is packet 7.
  uint8_t frame[9] = { 0xA5, 0x5A, 0x02, 0x00, 0x03, 0x00, 0x00, 0x07, 0x00 };
  frame[8] = crc8(&frame[2], 6);
  CHECK(frame[8] == 0x7D);
  // The CRC of the payload followed by its CRC is 0 (no final XOR).
  CHECK(crc8(&frame[2], 7) == 0x00);
  // Every single-bit error in the payload or in the CRC byte is caught.
  CHECK(acceptedAfterOneBitError(frame, 2, 8, 8) == 0);
}

TEST_CASE("crc8: an ultrasonic frame (Ultrasonic -> Main, 13 bytes)") {
  // AA 55 | F R B L in mm, uint16 little-endian | status | seq | crc8 over 2..11.
  // F = 300, R = 1200, B = 85, L = 2600 mm (the board's own order), all OK, packet 42.
  uint8_t frame[13] = { 0xAA, 0x55, 0x2C, 0x01, 0xB0, 0x04, 0x55, 0x00, 0x28, 0x0A, 0x00, 0x2A, 0x00 };
  frame[12] = crc8(&frame[2], 10);
  CHECK(frame[12] == 0x6D);
  CHECK(acceptedAfterOneBitError(frame, 2, 12, 12) == 0);
}

TEST_CASE("crc8: a camera frame (OpenMV -> Main, 11 bytes)") {
  // AA 55 | flags attackBearing attackDist openCornerBear keeperBearing
  // ownGoalBearing ballBearing ballDist | crc8 over bytes 2..9. Goal and ball
  // seen (flags 0x09); bearings -12, +7, -3, 0, +5 as int8; distances 80, 30.
  uint8_t frame[11] = { 0xAA, 0x55, 0x09, 0xF4, 0x50, 0x07, 0xFD, 0x00, 0x05, 0x1E, 0x00 };
  frame[10] = crc8(&frame[2], 8);
  CHECK(frame[10] == 0x64);
  CHECK(acceptedAfterOneBitError(frame, 2, 10, 10) == 0);
}
