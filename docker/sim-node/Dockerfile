FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    iproute2 \
    iputils-ping \
    nmap \
    netcat-openbsd \
    curl \
    tcpdump \
    dnsutils \
    procps \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    requests \
    paho-mqtt \
    pymodbus==3.6.9 \
    scapy

WORKDIR /opt/sim_scripts
COPY sim_scripts/ /opt/sim_scripts/
RUN chmod +x /opt/sim_scripts/*.py

CMD ["/bin/sh", "-c", "sleep infinity"]
