#!/bin/bash
# Read the complete 4 MB flash of the ESP-12S twice and compare (read-only).
# The chip must already be in bootloader mode (GPIO0 to GND while powering up).
set -e
PORT=${1:-/dev/cu.usbserial-0001}
cd "$(dirname "$0")/.."
mkdir -p backup
ESPTOOL=(esptool --port "$PORT" --before no-reset --after no-reset --baud 115200 --connect-attempts 8)
"${ESPTOOL[@]}" chip-id
"${ESPTOOL[@]}" read-flash 0 0x400000 backup/original_read1.bin
"${ESPTOOL[@]}" read-flash 0 0x400000 backup/original_read2.bin
shasum -a 256 backup/original_read*.bin
cmp backup/original_read1.bin backup/original_read2.bin && echo "IDENTICAL - backup ok"
