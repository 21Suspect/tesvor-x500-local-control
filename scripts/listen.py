"""Passive serial check: print raw bytes the module sends (no writes).
Original firmware at 115200 baud sends frames starting with 0xAA."""
import sys, time, serial
port = sys.argv[1] if len(sys.argv) > 1 else '/dev/cu.usbserial-0001'
for baud in (115200, 74880):
    s = serial.Serial(); s.port = port; s.baudrate = baud; s.timeout = 0.2
    s.dtr = False; s.rts = False; s.open()
    end = time.time() + 12; buf = b''
    while time.time() < end:
        buf += s.read(256)
    s.close()
    print(f'{baud} baud: {len(buf)} bytes', buf[:64].hex(' '))
