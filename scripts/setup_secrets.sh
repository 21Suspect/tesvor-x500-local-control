#!/usr/bin/env bash
# Creates esphome/secrets.yaml by asking for your Wi-Fi name and password.
# The other passwords are generated randomly. The file is git-ignored.
set -euo pipefail
cd "$(dirname "$0")/../esphome"
if [ -e secrets.yaml ]; then echo "secrets.yaml exists already - not overwriting."; exit 1; fi
read -r -p "Wi-Fi name (2.4 GHz capable): " SSID
read -r -s -p "Wi-Fi password (typing is hidden): " PW; echo
rnd() { LC_ALL=C tr -dc 'a-f0-9' </dev/urandom | head -c 20; }
umask 077
cat > secrets.yaml <<YAML
wifi_ssid: "$SSID"
wifi_password: "$PW"
ap_password: "$(rnd)"
ota_password: "$(rnd)"
web_user: "robot"
web_password: "$(rnd)"
YAML
echo "Wrote esphome/secrets.yaml (never commit it)."
