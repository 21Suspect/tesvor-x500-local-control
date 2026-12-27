#!/bin/bash
# Put the original WeBack firmware back (chip must be in bootloader mode).
set -e
PORT=${1:-/dev/cu.usbserial-0001}
cd "$(dirname "$0")/.."
esptool --port "$PORT" --before no-reset --after no-reset --baud 115200 \
  write-flash 0x0 backup/original_read1.bin
