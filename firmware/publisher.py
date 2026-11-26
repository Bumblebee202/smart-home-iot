import time
import network
import machine
import config as c
import ubinascii


class Publisher:
    def __init__(self):
        self.latest = None

    def _connect_wifi(self, wlan):
        if wlan.isconnected():
            return

        wlan.active(False)
        time.sleep_ms(500)

        wlan.active(True)
        time.sleep_ms(500)

        print('Wi-Fi connecting...')

        wlan.connect(c.WIFI_SSID, '')

        for _ in range(60):
            if wlan.isconnected():
                print('Wi-Fi connected:', wlan.ifconfig())
                return

            time.sleep_ms(500)

        raise OSError(
            'Wi-Fi unavailable, status={}'.format(wlan.status())
        )

    def run(self):
        from umqtt.simple import MQTTClient

        wlan = network.WLAN(network.STA_IF)

        client = None
        sent = None

        while True:
            try:
                self._connect_wifi(wlan)

                if client is None:
                    client = MQTTClient(
                        b'rgr-' + ubinascii.hexlify(machine.unique_id()),
                        c.MQTT_HOST,
                        keepalive=30
                    )

                    client.connect()

                    print('MQTT connected')

                    sent = None

                payload = self.latest

                if payload is not None and payload != sent:
                    client.publish(
                        c.MQTT_TOPIC.encode(),
                        payload.encode()
                    )

                    sent = payload

                    print('MQTT published')

                time.sleep_ms(500)

            except Exception as exc:
                print('MQTT retry:', exc)

                if client is not None:
                    try:
                        client.sock.close()
                    except Exception:
                        pass

                client = None

                time.sleep(5)