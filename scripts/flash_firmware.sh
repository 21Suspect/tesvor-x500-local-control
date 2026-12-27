#!/bin/bash
# Write the compiled firmware to 0x0 (chip must be in bootloader mode).
# Run `esphome compile esphome/tesvor-x500-web.yaml` first.
set -e
PORT=${1:-/dev/cu.usbserial-0001}
cd "$(dirname "$0")/.."
BIN=esphome/.esphome/build/tesvor-x500/.pioenvs/tesvor-x500/firmware.factory.bin
esptool --port "$PORT" --before no-reset --after no-reset --baud 115200 \
  write-flash --flash-size 4MB 0x0 "$BIN"
echo "Now: remove the GPIO0-GND link, unplug and replug USB so the chip boots normally."
