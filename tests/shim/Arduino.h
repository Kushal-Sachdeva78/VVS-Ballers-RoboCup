// ============================================================================
//  Arduino.h for the host tests: only the names that IRSensor.cpp and its
//  config.h use, so the IR ring's code builds on a PC unchanged.
//
//  PI, DEG_TO_RAD and radians() are the Teensy core's definitions
//  (cores/teensy4/wiring.h), and A0 .. A15 its Teensy 4.1 pin numbers
//  (cores/teensy4/pins_arduino.h). The ADC and the clock are stand-ins the tests
//  drive: analogRead(pin) returns fakeAdc[pin], and each call to micros() moves
//  fakeMicros on by 1000 us.
// ============================================================================
#ifndef TESTS_SHIM_ARDUINO_H
#define TESTS_SHIM_ARDUINO_H

#include <math.h>
#include <stdint.h>

#define PI           3.1415926535897932384626433832795
#define DEG_TO_RAD   0.017453292519943295769236907684886
#define radians(deg) ((deg)*DEG_TO_RAD)

#define INPUT 0

static const uint8_t A0 = 14;
static const uint8_t A1 = 15;
static const uint8_t A2 = 16;
static const uint8_t A3 = 17;
static const uint8_t A4 = 18;
static const uint8_t A5 = 19;
static const uint8_t A6 = 20;
static const uint8_t A7 = 21;
static const uint8_t A8 = 22;
static const uint8_t A9 = 23;
static const uint8_t A10 = 24;
static const uint8_t A11 = 25;
static const uint8_t A12 = 26;
static const uint8_t A13 = 27;
static const uint8_t A14 = 38;
static const uint8_t A15 = 39;

inline uint16_t fakeAdc[64] = {};   // the reading analogRead() returns for each pin
inline uint32_t fakeMicros = 0;

inline int      analogRead(uint8_t pin) { return fakeAdc[pin]; }
inline void     analogReadResolution(unsigned int) {}
inline void     analogReadAveraging(unsigned int) {}
inline void     pinMode(uint8_t, uint8_t) {}
inline uint32_t micros() { return fakeMicros += 1000; }

#endif   // TESTS_SHIM_ARDUINO_H
