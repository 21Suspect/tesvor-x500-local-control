"""Turn the upstream Home-Assistant/MQTT firmware config into a standalone one:
no MQTT, no HA API, but ESPHome's built-in web server (with login) and REST API."""
import re

s = open('orig.yaml', encoding='utf-8').read()
s = re.sub(r"mqtt:\n(?:  .*\n)+\n", "", s, count=1)
s = s.replace("""ota:
  - platform: esphome
    encryption:
      key: !secret tesvor_api_key

api:
  encryption:
    key: !secret tesvor_api_key
""", """ota:
  - platform: esphome
    password: !secret ota_password

# Own control page of the robot (no Home Assistant): http://tesvor-x500.local/
web_server:
  port: 80
  auth:
    username: !secret web_user
    password: !secret web_password
""")
s = s.replace('              id(mqtt_client).publish("${topic_prefix}/state", mqtt_state);\n',
              '              (void) mqtt_state;\n')
s = s.replace('                  id(mqtt_client).publish("${topic_prefix}/map/points", batch);\n',
              '                  (void) batch;\n')
assert 'mqtt_client' not in s, "unexpected leftover MQTT code"
s = "# ADAPTED from joschnurr/tesvor-x500-homeassistant (MIT): no MQTT/API, own web page + REST.\n" + s
open('tesvor-x500-web.yaml', 'w', encoding='utf-8').write(s)
print('patched', len(s), 'bytes')
