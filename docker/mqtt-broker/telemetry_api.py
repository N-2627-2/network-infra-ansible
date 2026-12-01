#!/usr/bin/env python3
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/v1/telemetry", methods=["POST"])
def receive_telemetry():
    payload = request.get_json(silent=True) or {}
    src = payload.get("source_ip", request.remote_addr)
    dev = payload.get("device_id", "unknown")
    print(f"[{datetime.now(timezone.utc).isoformat()}] Telemetry from {dev} ({src}): {payload}", flush=True)
    return jsonify({"status": "accepted", "received_from": src}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
