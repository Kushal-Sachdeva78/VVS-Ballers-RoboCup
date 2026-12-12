# Host-side unit tests for the firmware's pure logic: the link CRC-8, wrap180(),
# the attacker's fused boundary decision, the kicker timing of both roles and
# the IR ring's bearing. The tests build the firmware's own headers and
# IRSensor.cpp with the PC's g++, so they check the code the boards run.
#
#   make -C tests          build and run the tests
#   make -C tests clean    remove the test program
#
# The tests use doctest 2.4 (https://github.com/doctest/doctest). The copy in
# third_party/doctest/doctest.h is used if there is one, otherwise the system's
# (Debian and Ubuntu: sudo apt install doctest-dev). To use one elsewhere, set
# DOCTEST_INCLUDE to the folder that holds doctest/doctest.h:
#
#   make -C tests DOCTEST_INCLUDE=/path/to/doctest

FIRMWARE := ../RoboCup Internationals 2025-26/Firmware

DOCTEST_INCLUDE ?= third_party
CXX             ?= g++
CXXFLAGS        ?= -std=c++17 -O2 -Wall -Wextra -Werror
CPPFLAGS        += -isystem "$(DOCTEST_INCLUDE)" -Ishim "-I$(FIRMWARE)"

TESTS := test_main.cpp test_crc8.cpp test_wrap180.cpp test_boundary.cpp \
         test_kicker.cpp test_kicker_defender.cpp test_ir_bearing.cpp
# The IR ring's sensor class, built as it is for the Teensy.
FIRMWARE_SOURCES := "$(FIRMWARE)/IR_Ball_Sensor/Code2_Calibrated/IRSensor.cpp"

.PHONY: all test firmware_tests clean

all: test

test: firmware_tests
	./firmware_tests

# Always rebuilt (a few seconds): the firmware files it compiles live in folders
# whose names contain spaces, which make cannot track as prerequisites.
firmware_tests:
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -o $@ $(TESTS) $(FIRMWARE_SOURCES)

clean:
	rm -f firmware_tests firmware_tests.exe
