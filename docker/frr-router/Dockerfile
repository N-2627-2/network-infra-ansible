FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    frr \
    keepalived \
    nftables \
    wireguard-tools \
    python3 \
    iproute2 \
    iputils-ping \
    tcpdump \
    net-tools \
    netcat-openbsd \
    procps \
    && rm -rf /var/lib/apt/lists/* \
    && sed -i 's/^ospfd=no/ospfd=yes/' /etc/frr/daemons \
    && sed -i 's/^zebra=no/zebra=yes/' /etc/frr/daemons

CMD ["/bin/sh", "-c", "sleep infinity"]
