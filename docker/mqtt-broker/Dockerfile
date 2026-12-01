FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    mosquitto \
    mosquitto-clients \
    iproute2 \
    iputils-ping \
    curl \
    netcat-openbsd \
    procps \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir flask

COPY mosquitto.conf /etc/mosquitto/conf.d/securechain.conf
COPY telemetry_api.py /opt/telemetry_api.py

CMD ["/bin/sh", "-c", "sleep infinity"]
