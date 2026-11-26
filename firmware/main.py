import time, json
import _thread
from publisher import Publisher
from machine import Pin, I2C
import config as c
from sensors import Sensors
from controllers import heating, lighting, power

heat_pin = Pin(26, Pin.OUT, value=c.RELAY_OFF)
light_pin = Pin(25, Pin.OUT, value=c.RELAY_OFF)
sensors = Sensors()
try:
    from ssd1306 import SSD1306_I2C
    display = SSD1306_I2C(128, 64, I2C(0, scl=Pin(22), sda=Pin(21)))
except Exception as exc:
    print('OLED unavailable:', exc)
    display = None
publisher = Publisher()
if c.MQTT_ENABLED:
    _thread.start_new_thread(publisher.run, ())
heat = light = False
last_motion = None
last = time.ticks_ms()
last_publish = time.ticks_add(last, -c.TELEMETRY_MS)
energy = 0.0
while True:
    indoor, outdoor, lux, motion = sensors.read()
    now = time.ticks_ms()
    energy += power(heat, light) * time.ticks_diff(now, last) / 3600000000
    last = now
    if motion:
        last_motion = now
    occupied = last_motion is not None and time.ticks_diff(now, last_motion) < c.PRESENCE_MS
    heat = heating(heat, indoor, occupied)
    light = lighting(light, lux, occupied)
    heat_pin.value(c.RELAY_ON if heat else c.RELAY_OFF)
    light_pin.value(c.RELAY_ON if light else c.RELAY_OFF)
    if display:
        display.fill(0)
        for i, line in enumerate(('In: %s C' % indoor, 'Out: %s C' % outdoor, 'Lux: %.0f' % lux, 'Presence: %d' % occupied, 'Heat:%d Light:%d' % (heat, light), 'Power: %d W' % power(heat, light))):
            display.text(line, 0, i*10)
        display.show()
    if time.ticks_diff(now, last_publish) >= c.TELEMETRY_MS:
        last_publish = now
        payload = json.dumps(dict(uptime_ms=now, indoor_temperature=indoor, outdoor_temperature=outdoor, illuminance=lux, motion_detected=int(motion), heating_enabled=int(heat), lighting_enabled=int(light), power_w=power(heat, light), energy_kwh=round(energy, 6)))
        print(payload)
        publisher.latest = payload
    time.sleep_ms(250)
