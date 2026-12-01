FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    iproute2 \
    iputils-ping \
    tcpdump \
    procps \
    && rm -rf /var/lib/apt/lists/*

CMD ["/bin/sh", "-c", "sleep infinity"]
