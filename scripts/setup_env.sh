#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -z "${GNS3_SERVER:-}" ]]; then
  if curl -sf http://127.0.0.1:80/v2/version >/dev/null 2>&1; then
    GNS3_SERVER="http://127.0.0.1:80"
  else
    GNS3_SERVER="http://127.0.0.1:3080"
  fi
fi

COMPUTE_ID="${COMPUTE_ID:-local}"

echo "[1/4] Loading Linux networking kernel modules (8021q, nf_tables)..."
for mod in 8021q nf_tables nft_nat nft_masq nft_chain_nat; do
  sudo modprobe "${mod}" 2>/dev/null || true
done

echo "[2/4] Checking required packages & Ansible community.docker collection..."
if command -v apt-get >/dev/null 2>&1; then
  if ! command -v jq >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
    sudo apt-get update -y
    sudo apt-get install -y python3 python3-pip curl jq
  else
    echo "  -> Required OS packages already installed."
  fi
fi

if ! command -v ansible-playbook >/dev/null 2>&1; then
  python3 -m pip install --break-system-packages requests pyyaml ansible 2>/dev/null ||     python3 -m pip install requests pyyaml ansible
else
  echo "  -> Ansible already installed."
fi

if ! ansible-galaxy collection list 2>/dev/null | grep -q "community.docker"; then
  echo "  -> Installing Ansible community.docker collection..."
  ansible-galaxy collection install community.docker --force
else
  echo "  -> Ansible community.docker collection already installed."
fi

echo "[3/4] Building lightweight Docker images (reuses local cache if already built)..."
docker build -t securechain/frr-router:latest "${ROOT_DIR}/docker/frr-router"
docker build -t securechain/l2-switch:latest "${ROOT_DIR}/docker/l2-switch"
docker build -t securechain/mqtt-broker:latest "${ROOT_DIR}/docker/mqtt-broker"
docker build -t securechain/sim-node:latest "${ROOT_DIR}/docker/sim-node"

echo "[4/4] Registering GNS3 Docker templates via REST API..."
python3 - <<PYEOF
import requests

SERVER = "${GNS3_SERVER}".rstrip("/")
COMPUTE = "${COMPUTE_ID}"

def upsert_template(payload):
    name = payload["name"]
    templates = requests.get(f"{SERVER}/v2/templates", timeout=30).json()
    for t in templates:
        if t.get("name") == name:
            r = requests.put(f"{SERVER}/v2/templates/{t['template_id']}", json=payload, timeout=30)
            r.raise_for_status()
            print(f"  -> Updated GNS3 template: {name} ({t['template_id']})")
            return
    r = requests.post(f"{SERVER}/v2/templates", json=payload, timeout=30)
    r.raise_for_status()
    print(f"  -> Created GNS3 template: {name} ({r.json()['template_id']})")

ver = requests.get(f"{SERVER}/v2/version", timeout=15)
ver.raise_for_status()
print(f"  -> Connected to GNS3 Server v{ver.json().get('version')} at {SERVER}")

upsert_template({
    "name": "SecureChain-FRR",
    "template_type": "docker",
    "compute_id": COMPUTE,
    "category": "router",
    "symbol": ":/symbols/classic/router.svg",
    "image": "securechain/frr-router:latest",
    "adapters": 10,
    "console_type": "telnet",
    "console_auto_start": False,
    "start_command": "/bin/sh -c 'sleep infinity'"
})

upsert_template({
    "name": "SecureChain-L2Switch",
    "template_type": "docker",
    "compute_id": COMPUTE,
    "category": "switch",
    "symbol": ":/symbols/classic/ethernet_switch.svg",
    "image": "securechain/l2-switch:latest",
    "adapters": 10,
    "console_type": "telnet",
    "console_auto_start": False,
    "start_command": "/bin/sh -c 'sleep infinity'"
})

upsert_template({
    "name": "SecureChain-MQTTBroker",
    "template_type": "docker",
    "compute_id": COMPUTE,
    "category": "guest",
    "symbol": ":/symbols/classic/server.svg",
    "image": "securechain/mqtt-broker:latest",
    "adapters": 1,
    "console_type": "telnet",
    "console_auto_start": False,
    "start_command": "/bin/sh -c 'sleep infinity'"
})

upsert_template({
    "name": "SecureChain-SimNode",
    "template_type": "docker",
    "compute_id": COMPUTE,
    "category": "guest",
    "symbol": ":/symbols/classic/computer.svg",
    "image": "securechain/sim-node:latest",
    "adapters": 1,
    "console_type": "telnet",
    "console_auto_start": False,
    "start_command": "/bin/sh -c 'sleep infinity'"
})
PYEOF

echo "[OK] Setup and GNS3 template registration complete."
