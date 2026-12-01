#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if [[ -z "${GNS3_SERVER:-}" ]]; then
  if curl -sf http://127.0.0.1:80/v2/version >/dev/null 2>&1; then
    export GNS3_SERVER="http://127.0.0.1:80"
  elif curl -sf http://127.0.0.1:3080/v2/version >/dev/null 2>&1; then
    export GNS3_SERVER="http://127.0.0.1:3080"
  else
    echo "ERROR: Could not reach local GNS3 server on port 80 or 3080."
    exit 1
  fi
fi

export COMPUTE_ID="${COMPUTE_ID:-local}"

echo "====================================================================="
echo "  SecureChain Network & Security IaC (Zero-SSH Docker + Ansible)"
echo "  GNS3 Server: ${GNS3_SERVER} (compute: ${COMPUTE_ID})"
echo "====================================================================="

echo ""
echo "[STAGE 1/4] Checking lightweight Docker images & GNS3 templates..."
./scripts/setup_env.sh

echo ""
echo "[STAGE 2/4] Creating GNS3 topology, wiring 45 links & generating live Ansible inventory..."
python3 scripts/build_topology.py \
  --server "${GNS3_SERVER}" \
  --compute "${COMPUTE_ID}" \
  --recreate

echo ""
echo "[STAGE 3/4] Waiting 5s for GNS3 ubridge interfaces, then running Ansible..."
sleep 5

(
  cd ansible
  ansible-playbook -i inventory/hosts.yml playbooks/site.yml
  echo ""
  echo "[STAGE 4/4] Waiting 8s for OSPF, STP & VRRP convergence, then running security tests..."
  sleep 8
  GNS3_SERVER="${GNS3_SERVER}" ansible-playbook -i inventory/hosts.yml playbooks/verify.yml
)

echo ""
echo "====================================================================="
echo "  DEPLOYMENT COMPLETE! ALL SECURITY & ROUTING TESTS PASSED!"
echo "  Open GNS3 GUI on Windows -> File -> Open Project -> SecureChain-Warehouse-IaC"
echo "====================================================================="
