#!/usr/bin/env python3
import argparse
import json
import os
import random
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

BROKER = os.environ.get("MQTT_BROKER", "10.20.10.20")
PORT = int(os.environ.get("MQTT_PORT", "1883"))


def publish_loop(mode: str):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"sim-{mode}-{random.randint(100,999)}")
    stock_count = 120
    cartons_packed = 500
    lat, lon = 30.7865, 31.0004

    while True:
        try:
            client.connect(BROKER, PORT, 60)
            client.loop_start()
            print(f"[MQTT-{mode}] Connected to broker {BROKER}:{PORT}", flush=True)
            break
        except Exception:
            time.sleep(3)

    while True:
        ts = datetime.now(timezone.utc).isoformat()
        if mode in ("scanner", "all"):
            stock_count = max(15, stock_count - random.choice([0, 1, 2]))
            client.publish("securechain/acme/warehouse-1/scanner/sensor-wh1-0007/telemetry", json.dumps({
                "device_id": "sensor-wh1-0007", "site_id": "warehouse-1", "ts": ts,
                "sku": "SKU-1042", "stock_count": stock_count
            }))
        if mode in ("tracker", "all"):
            lat += random.uniform(-0.001, 0.002)
            lon += random.uniform(-0.001, 0.002)
            client.publish("securechain/acme/warehouse-1/tracker/truck-wh1-0003/telemetry", json.dumps({
                "device_id": "truck-wh1-0003", "site_id": "warehouse-1", "ts": ts,
                "lat": round(lat, 5), "lon": round(lon, 5),
                "speed": round(random.uniform(45.0, 75.0), 1),
                "temperature_c": round(random.uniform(2.0, 5.5), 2)
            }))
        if mode in ("packing", "all"):
            cartons_packed += random.randint(1, 5)
            client.publish("securechain/acme/warehouse-1/packing/packing-wh1-0001/telemetry", json.dumps({
                "device_id": "packing-wh1-0001", "site_id": "warehouse-1", "ts": ts,
                "cartons_packed": cartons_packed, "error_count": 0
            }))
        time.sleep(5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["scanner", "tracker", "packing", "all"], default="all")
    args = parser.parse_args()
    publish_loop(args.mode)
