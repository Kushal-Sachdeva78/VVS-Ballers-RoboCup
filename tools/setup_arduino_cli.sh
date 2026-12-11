#!/usr/bin/env bash
# Install the exact cores and libraries the firmware build check uses.
# CI runs this on every build; run it once on a fresh machine to build the same
# way locally. Needs arduino-cli 1.5.1 on the PATH.
#
#   bash tools/setup_arduino_cli.sh
#
# To keep these away from your normal Arduino setup, point arduino-cli at a
# separate config first, e.g.  export ARDUINO_CONFIG_FILE=/path/to/arduino-cli.yaml
set -euo pipefail

TEENSY_INDEX="https://www.pjrc.com/teensy/package_teensy_index.json"

arduino-cli core update-index --additional-urls "$TEENSY_INDEX"
arduino-cli core install --additional-urls "$TEENSY_INDEX" \
  "teensy:avr@1.62.0" \
  "arduino:megaavr@1.8.8"

arduino-cli lib update-index
arduino-cli lib install --no-deps \
  "Adafruit BNO055@1.6.4" \
  "Adafruit Unified Sensor@1.1.15" \
  "Adafruit BusIO@1.17.4" \
  "RF24@1.6.2"

arduino-cli version
arduino-cli core list
arduino-cli lib list
