import argparse
import json
import os
from datetime import datetime, timezone
from .storage import connect, insert
from .simulation import generate


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    gen = commands.add_parser("generate")
    gen.add_argument("--count", type=int, default=60)
    gen.add_argument("--seed", type=int, default=42)
    commands.add_parser("listen")
    args = parser.parse_args()
    db = os.getenv("DB_PATH", "data/telemetry.db")
    with connect(db) as connection:
        if args.command == "generate":
            if args.count < 1:
                parser.error("--count must be positive")
            for reading in generate(count=args.count, seed=args.seed):
                insert(connection, reading)
            print(f"Inserted {args.count} synthetic readings into {db}")
        else:
            import paho.mqtt.client as mqtt
            def on_connect(client, userdata, flags, reason_code, properties):
                if reason_code == 0:
                    client.subscribe(os.getenv("MQTT_TOPIC", "smart-home/room-1/telemetry"))
                    print("MQTT subscribed", flush=True)
                else:
                    print("MQTT connection rejected:", reason_code)
            def on_message(client, userdata, message):
                try:
                    reading = json.loads(message.payload)
                    reading["source"] = "mqtt"
                    reading["timestamp"] = datetime.now(timezone.utc).isoformat()
                    insert(connection, reading)
                    connection.commit()
                    print("Stored MQTT reading:", reading.get("timestamp"))
                except (ValueError, TypeError, KeyError, AttributeError) as exc:
                    print("Rejected MQTT payload:", exc)
            client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
            client.on_connect = on_connect
            client.on_message = on_message
            client.connect(os.getenv("MQTT_HOST", "localhost"), 1883, 60)
            client.loop_forever()

if __name__ == "__main__":
    main()
