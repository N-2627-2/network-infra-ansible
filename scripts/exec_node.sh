#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <GNS3_NODE_NAME> <COMMAND...>"
  exit 1
fi

NODE_NAME="$1"
shift

if [[ -z "${GNS3_SERVER:-}" ]]; then
  if curl -sf http://127.0.0.1:80/v2/version >/dev/null 2>&1; then
    GNS3_SERVER="http://127.0.0.1:80"
  else
    GNS3_SERVER="http://127.0.0.1:3080"
  fi
fi

CID=$(python3 - "${GNS3_SERVER}" "${NODE_NAME}" <<'PYEOF'
import sys, requests
server, node_name = sys.argv[1].rstrip("/"), sys.argv[2]
projects = requests.get(f"{server}/v2/projects", timeout=15).json()
proj = next((p for p in projects if p["name"] == "SecureChain-Warehouse-IaC"), None)
if not proj:
    sys.exit("Project SecureChain-Warehouse-IaC not found")
nodes = requests.get(f"{server}/v2/projects/{proj['project_id']}/nodes", timeout=15).json()
node = next((n for n in nodes if n["name"] == node_name), None)
if not node:
    sys.exit(f"Node {node_name} not found")
cid = node.get("properties", {}).get("container_id")
if not cid:
    sys.exit(f"Node {node_name} has no active Docker container_id")
print(cid)
PYEOF
)

exec docker exec -it "${CID}" "$@"
