# Tesvor X500 without the WeBack cloud (ESP-12S + ESPHome + Siri)

The Tesvor X500 / X500 Pro is only controllable through the WeBack cloud. When the
WeBack servers stopped accepting new accounts (Dec 2026: "Service-Fehler-Ausnahme",
no verification mail or SMS, not even with region China), a new robot could not be
set up at all. This repo documents how we replaced the firmware of the robot's own
Wi-Fi module so that it runs **locally**: a login-protected web page on the robot,
a REST API, and iPhone/Siri Shortcuts. No account, no cloud.

It builds on two MIT-licensed projects, whose protocol work this relies on:
[joschnurr/tesvor-x500-homeassistant](https://github.com/joschnurr/tesvor-x500-homeassistant)
and [hannes813/tesvor-x500-pro-esphome-vacuum](https://github.com/hannes813/tesvor-x500-pro-esphome-vacuum)
(see `LICENSE-*`). The difference here: no Home Assistant and no MQTT broker needed,
and a step-by-step guide for a Mac with a cheap CP2102 USB-serial adapter.

## What works (and how sure we are)

Checked during the setup session by actually running the commands:

- Adapter detected on macOS without any driver (`/dev/cu.usbserial-0001`).
- Module identified: ESP8266EX, 4 MB flash (Winbond, ID `ef 4016`).
- Original firmware read twice, both 4 MB dumps byte-identical (same SHA-256).
- New firmware written and hash-verified; module joined the 2.4 GHz Wi-Fi and
  answered at `http://tesvor-x500.local/` (HTTP 401 without login, 200 with login).
- REST: `GET /sensor/battery` returned JSON; `POST /button/Stop/press` and
  `POST /select/Wischintensität/set?option=Standard` returned HTTP 200 (module on the bench, not in the robot).
- 11 Shortcuts generated, signed and imported into the Shortcuts app on the Mac.

Reported by the robot's owner, not independently verified by the author of this
text: the module in the robot, and the Siri phrases starting/stopping the robot.
Fan speed is not controllable (upstream: commands are acknowledged, no effect).
The map is a driven route, not a room map. The robot's original firmware talks
UART at 115200 baud with frames starting `0xAA`; that is how the module was
recognised as alive before flashing.

## Hardware you need

- Tesvor X500 / X500 Pro with the removable Wi-Fi module (small carrier board with an
  **ESP-12S**, 4-wire cable: red 3.3 V, black GND, green and yellow serial data).
- USB-serial adapter **3.3 V** (CP2102 / CH340 / FTDI). We used a CP2102 "HW-598A" with pins
  `3V3 TXD RXD GND +5V`. **Never use the 5 V pin.**
- A way to tie **GPIO0 to GND** while the chip powers up (a wire taped onto two pads is enough, no
  soldering needed; soldering is more reliable).
- A Mac (steps below), Python 3.

## Step by step

### 0. Safety
Unplug the robot's battery before touching anything. Everything below is powered
from the USB adapter only. 3.3 V logic only.

### 1. Install the tools (macOS)
```bash
python3 -m venv venv && source venv/bin/activate
pip install esptool esphome pyserial
```

### 2. Get the module out and wire it
Unplug the 4-pin cable from the main board (J21), so the module hangs on its cable
only. Connect the adapter to the cable wires of the module (adapter TX goes to the
module's RX line, adapter RX to its TX line, i.e. **crossed**):

| Module cable | Adapter |
|---|---|
| red (3.3 V) | 3V3 |
| black (GND) | GND |
| green (robot TX → module RX) | TXD |
| yellow (robot RX ← module TX) | RXD |

The TX/RX assignment was wrong on our first try (nothing received). After swapping TXD/RXD,
the module's original firmware sent a frame `AA 04 05 00 00 00 05` at 115200 baud, which proves power and
both data lines (`python scripts/listen.py`, read-only).

### 3. Enter bootloader mode (GPIO0 to GND)
GPIO0 is only sampled at power-up. Antenna end of the ESP-12S on your left,
text upright: on the long pad row near the cables, pads counted from the antenna
end are `TXD, RXD, IO5, IO4, **IO0**, IO2, IO15, **GND**`. So **GPIO0 is the 5th pad and GND the 8th.**
(Check with a close-up photo of your own module; verify with a multimeter if you have one.)

1. Unplug the adapter from the USB port.
2. Connect GPIO0 to GND (tape a wire over both pads).
3. Plug the USB adapter in. Hold the link for about 10 s, then you may release it.
   Do not cut the power afterwards, or the chip leaves bootloader mode.

Check: `esptool --port /dev/cu.usbserial-0001 --before no-reset --after no-reset chip-id`
must print `ESP8266EX`. If you see `Invalid head of packet (0xAA)` the chip booted
the normal firmware: the GPIO0 contact was not there at power-up; redo step 3.

Note: the adapter has no reset/DTR line connected, so always use `--before no-reset --after no-reset`.

### 4. Back up the original firmware (do not skip)
```bash
scripts/backup_flash.sh      # two reads of 4 MB, compares them
```
About 6.5 minutes per read at 115200 baud (fast baud rates made the chip stop responding
for us). Keep `backup/` in at least two places. It may contain Wi-Fi data, so it is git-ignored.
Restore with `scripts/restore_original.sh` (chip in bootloader mode).

### 5. Configure and build the firmware
```bash
./scripts/setup_secrets.sh                   # asks for Wi-Fi name + password, generates the other passwords
cd esphome   # (run the script from the repo root: ./scripts/setup_secrets.sh, then cd esphome)
# manual alternative: cp secrets.yaml.example secrets.yaml and edit it
python3 patch.py                           # optional: regenerates tesvor-x500-web.yaml from orig.yaml
esphome compile tesvor-x500-web.yaml       # first run downloads the toolchain, a few minutes
```
Rebuild after every change of `secrets.yaml` (the Wi-Fi password is compiled in).
The Wi-Fi must offer 2.4 GHz; a network that offers 2.4 and 5 GHz under one name worked.

### 6. Flash
With the chip still in bootloader mode (step 3):
```bash
scripts/flash_firmware.sh
```
It writes `firmware.factory.bin` to `0x0` and verifies the hash. Then **remove the GPIO0-GND link**
and replug the USB adapter. After about 30 s the module is in your Wi-Fi.

### 7. Test on the bench
```bash
ping tesvor-x500.local
curl -u robot:YOURPASSWORD http://tesvor-x500.local/sensor/battery
```
Battery 0 and empty status are normal while the module is not connected to the robot.

### 8. Put it back in the robot
Disconnect the adapter, plug the module's 4-pin cable back into J21 (colour order green, yellow, black, red),
place the module so the antenna does not touch metal or the battery, connect the battery, switch the robot on.
Open `http://tesvor-x500.local/` (user from `secrets.yaml`). Test **Stop** first, then **Smart Cleaning**.
Give the robot a fixed IP in your router if mDNS names are unreliable on your network.

### 9. Siri / Shortcuts (macOS + iPhone)
```bash
python3 shortcuts/gen_shortcuts.py
open "shortcuts/Roboter starten.shortcut"     # click "Add Shortcut"; repeat per file
```
Each shortcut is a single "Get Contents of URL" action (POST, header `Authorization: Basic ...`).
The file name is the Siri phrase, e.g. "Hey Siri, Roboter starten", "Staubsaugen",
"Roboter stoppen", "Roboter Ladestation", "Wischen hoch". With iCloud sync for Shortcuts they appear on the iPhone.
On first use iOS may ask for local network access. The files contain the web login,
so they are git-ignored; do not share them.

REST cheat sheet (all need basic auth):

| Action | Call |
|---|---|
| Start (smart) | `POST /button/Smart%20Cleaning/press` |
| Stop | `POST /button/Stop/press` |
| Back to dock | `POST /button/Go%20Charge/press` |
| Spot / Edge / Zigzag | `POST /button/Spot%20Cleaning/press`, `/button/Edge%20Cleaning/press`, `/button/Zickzack%20Wischen/press` |
| Mop intensity | `POST /select/Wischintensit%C3%A4t/set?option=Niedrig\|Standard\|Hoch\|Aus` |
| Battery / state | `GET /sensor/battery`, `GET /text_sensor/state` |

## Security notes
- The web page uses HTTP basic auth over plain HTTP: anyone in your Wi-Fi who sniffs traffic can read the login.
  Use a strong, unique password and do not expose the robot to the internet.
- Do not commit `secrets.yaml`, `backup/`, `*.bin` or `*.shortcut`.

## Troubleshooting
| Symptom | Cause / fix |
|---|---|
| `Invalid head of packet (0xAA)` | Not in bootloader mode; GPIO0 must be low at power-up (step 3) |
| Nothing received at all | TX/RX not crossed, or a loose power wire; swap TXD/RXD |
| Read stops after switching to 460800 baud | Stay at 115200 |
| Module not in Wi-Fi | 5 GHz-only network, wrong password (rebuild after editing secrets), or weak signal in the housing; the fallback hotspot `Tesvor X500 Fallback` appears if Wi-Fi fails |
