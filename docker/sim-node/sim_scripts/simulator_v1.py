#!/usr/bin/env python3
import os
import time
import random
import requests
from datetime import datetime, timezone

GNS3_TARGET_URL = os.environ.get("GNS3_TARGET_URL", "http://10.20.10.20:5000/api/v1/telemetry")

DEVICES = [
    {"id": "factory_sensor_01", "zone": "assembly_line_A", "ip": "10.20.30.10"},
    {"id": "factory_sensor_02", "zone": "assembly_line_B", "ip": "10.20.30.11"},
    {"id": "warehouse_node_01", "zone": "shipping_bay", "ip": "10.20.30.12"}
]

ROGUE_DEVICES = [
    {"id": "rogue_infiltrator_99", "zone": "unknown_zone", "ip": "10.20.30.45"}
]


def build_normal_packet(device):
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "device_id": device["id"],
        "zone": device["zone"],
        "source_ip": device["ip"],
        "metrics": {
            "temperature_c": round(random.uniform(22.0, 25.5), 2),
            "pressure_psi": round(random.uniform(99.0, 101.5), 2),
            "cpu_load_pct": round(random.uniform(10.0, 25.0), 2)
        }
    }


def build_attack_packet(attack_type):
    rogue = random.choice(ROGUE_DEVICES)
    if attack_type == "spoofing":
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "device_id": rogue["id"],
            "zone": "compromised_zone",
            "source_ip": rogue["ip"],
            "metrics": {"temperature_c": 999.9, "pressure_psi": 0.0, "cpu_load_pct": 99.9}
        }
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "device_id": rogue["id"],
        "zone": "external_probe",
        "source_ip": rogue["ip"],
        "target_ports": [22, 80, 443, 8080],
        "event": "port_scan"
    }


def transmit_packet(payload):
    try:
        response = requests.post(GNS3_TARGET_URL, json=payload, timeout=1.5)
        return response.status_code
    except requests.exceptions.RequestException:
        return None


def main():
    print("SecureChain Traffic Generator [Production v1.0] Started.", flush=True)
    while True:
        roll = random.random()
        if roll < 0.65:
            packet = build_normal_packet(random.choice(DEVICES))
        elif roll < 0.85:
            packet = build_attack_packet("spoofing")
        else:
            packet = build_attack_packet("scan")
        status_code = transmit_packet(packet)
        print(f"Sent packet from {packet['source_ip']} -> Status: {status_code or 'Unreachable'}", flush=True)
        time.sleep(random.uniform(1.0, 2.5))


if __name__ == "__main__":
    main()
