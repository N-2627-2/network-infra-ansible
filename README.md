# SecureChain — Warehouse Network & Security

An end-to-end, **Zero-Touch Infrastructure as Code (IaC)** deployment of the **SecureChain** smart warehouse & factory network topology in GNS3. The entire 37-node, 45-link enterprise/OT/IoT architecture is built, wired, configured, and security-verified automatically using **Python (GNS3 REST API)**, **Docker**, **FRRouting (FRR)**, **Linux 802.1Q Bridges**, **nftables**, and **Ansible**.

---

## 1. Architecture Overview

The topology is organized into four functional layers with full redundancy and strict Zero-Trust segmentation:

* **WAN & Edge Layer (`ISP-Router`, `Switch2`, `EdgeRouter1`, `EdgeRouter2`):**
  * `ISP-Router` (`198.51.100.1/29`) simulates the external ISP with a loopback test target (`203.0.113.10`). Port `eth0` is intentionally left open for future **AWS Cloud / NAT** integration.
  * `EdgeRouter1` & `EdgeRouter2` run **FRR OSPF (Area 0)** in a full mesh with the Core switches, **Source NAT (Masquerade)** for authorized VLANs only, and a **Stateful WAN Firewall (`nftables`)** blocking unsolicited inbound traffic and unauthorized outbound IoT/OT/Quarantine traffic.
* **Core L3 Layer (`Multilayer_Switch0`, `Multilayer_Switch1`):**
  * **Active / Standby HA** using **Keepalived (VRRP)**: `Multilayer_Switch0` is the VRRP **MASTER** (`Priority 200`, `OSPF Cost 10`) and `Multilayer_Switch1` is the **BACKUP** (`Priority 100`, `OSPF Cost 100`) to ensure symmetric stateful return paths.
  * **VLAN-Aware Bridge (`br0`) + SVIs (`br0.10`–`br0.99`) + STP** for inter-VLAN routing and loop prevention.
  * **Zero-Trust Stateful Firewall (`nftables`)** with a **`default-drop`** forward policy and a dynamic `@quarantine_ips` set for instant host isolation.
* **Access L2 Layer (10 Switches & APs):**
  * Dual-homed access switches (`Switch0`, `Switch1`, `Switch3`, `Switch4`, `Switch6`, `Switch8`), `AP0-Corp`, `AP1-Guest`, `Home-Gateway1`, and WAN `Switch2`.
  * Configured with **802.1Q Trunk/Access ports** and **STP** to prevent loops across dual uplinks.
* **Endpoints, Services & Simulators (22 Nodes):**
  * **`MQTT-Broker` (`10.20.10.20`):** Runs **Mosquitto** (`TCP/1883`) + Flask **Telemetry API** (`TCP/5000`).
  * **`Filling-Line-PLC` (`10.20.40.10`):** Runs a live **Modbus TCP Server** (`TCP/502`) exposing holding registers.
  * **IoT & OT Simulators (`SBC0-Sensors`, `Inventory-Scanner`, `Truck-Tracker`, `Packing-Station`):** Continuously publish realistic MQTT telemetry and HTTP payloads (`simulator_v1.py`).
  * **`Rogue-Sensor` (`10.20.30.45`):** Hosts `rogue_attacker.py` to execute lab Attack Scenarios **A–E**.

---

## 2. VLAN & Zero-Trust Segmentation Matrix

| VLAN | Name | Subnet | VRRP Gateway | Key Nodes | Allowed Traffic | Blocked Traffic |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **10** | Servers | `10.20.10.0/24` | `10.20.10.1` | `Backup-Server` (`.10`), `Ansible-Control` (`.15`), `MQTT-Broker` (`.20`) | Modbus (`502`) to OT, SSH (`22`) to Quarantine, WAN/Cloud NAT | Unauthorized inter-VLAN access |
| **20** | Corporate Users | `10.20.20.0/24` | `10.20.20.1` | `IT-PC` (`.10`), `HR-PC` (`.11`), `PC1/2`, `Printer0` | Web (`80/443`) to Servers, WAN/Cloud NAT | **All OT (VLAN 40)** & IoT |
| **30** | IoT Devices | `10.20.30.0/24` | `10.20.30.1` | `SBC0-Sensors` (`.10`), `Scanner` (`.11`), `Tracker` (`.12`), `Rogue-Sensor` (`.45`) | **Only** `10.20.10.20` on `1883, 8883, 5000` | **OT/Modbus (`502`)**, WAN, all other VLANs |
| **40** | OT Production | `10.20.40.0/24` | `10.20.40.1` | `Filling-Line-PLC` (`.10`), `Packing-Station` (`.11`) | `Packing-Station` MQTT to `10.20.10.20` + established Modbus replies | Internet/WAN, IoT, Corporate |
| **50** | Corp Wireless | `10.20.50.0/24` | `10.20.50.1` | `Laptop0` (`.10`), `Smartphone4` (`.11`), `Tablet-PC0` (`.12`) | Web (`80/443`) to Servers, WAN/Cloud NAT | **All OT (VLAN 40)** |
| **60** | Guest Wireless | `10.20.60.0/24` | `10.20.60.1` | `Smartphone3` (`.10`) | Internet only (`DNS 53`, `HTTP/HTTPS 80/443`) | **All internal RFC1918 networks** |
| **70** | Voice | `10.20.70.0/24` | `10.20.70.1` | `IP-Phone0` (`.10`), `Home-VoIP1` (`.11`), `Emergency-Phone` (`.12`) | SIP (`5060-5061`) & RTP (`10000-20000`) to Servers | Isolated from all other VLANs & WAN |
| **90** | Management | `10.20.90.0/24` | `10.20.90.1` | `Management-PC` (`.10`) | SSH (`22`), HTTPS (`443`), ICMP to managed infra | All other ports |
| **99** | Quarantine | `10.20.99.0/24` | `10.20.99.1` | *(Empty by default; isolated hosts moved here)* | Inbound SSH (`22`) from VLAN 10 & 90 only | **100% of outbound traffic dropped** |

---

## 3. Repository Structure
securechain-network-iac/
├── START_HERE.bat                  # One-click Windows launcher
├── deploy_windows.ps1              # Transfers repo to GNS3 VM & triggers run_all.sh
├── run_all.sh                      # Master 4-stage pipeline on GNS3 VM
├── Makefile                        # Convenience shortcuts (verify, quarantine-demo, etc.)
├── docker/
│   ├── frr-router/                 # FRRouting + Keepalived + nftables image
│   ├── l2-switch/                  # Linux 802.1Q VLAN bridge + STP image
│   ├── mqtt-broker/                # Mosquitto + Flask Telemetry API image
│   └── sim-node/                   # Python endpoint image + MQTT/Modbus/Attack scripts
├── scripts/
│   ├── setup_env.sh                # Builds Docker images & registers GNS3 templates
│   ├── build_topology.py           # Builds 37 nodes, 45 links & generates Ansible inventory
│   └── exec_node.sh                # Helper to run commands inside any GNS3 container
└── ansible/
    ├── inventory/
    │   ├── group_vars/all.yml      # Centralized VLANs, IPs & Quarantine Allowlist
    │   └── hosts.yml               # Auto-generated live Docker container inventory
    ├── roles/                      # frr_isp, frr_edge, frr_core_mls, l2_switch, endpoint
    └── playbooks/
        ├── site.yml                # Configures all 37 nodes
        ├── verify.yml              # Automated Tests A–G (OSPF, VRRP, NAT, Firewall)
        └── quarantine.yml          # Automated ACL / VLAN 99 isolation + Allowlist guardrail
```

---

## 4. Quick Start (Deployment)

### Prerequisites
* Windows host with **GNS3** and **GNS3 VM** (VMware/VirtualBox) running and reachable over SSH.
* Default GNS3 VM credentials (`gns3` / `gns3`).

### Step 1: Deploy Everything in One Click
1. Ensure **GNS3 VM** is powered on and note its IP address (e.g., `192.168.237.128`).
2. Double-click **`START_HERE.bat`** on Windows.
3. Enter the GNS3 VM IP and password when prompted.
4. Wait for the 4 automated stages (Docker build -> GNS3 topology build -> Ansible configuration -> Automated verification) to finish with **`ALL DONE!`**.

> **Note:** If you restart the GNS3 VM or stop the nodes later, simply re-run `START_HERE.bat` (takes ~1 minute since Docker images are already cached) to restore all live IPs, routing, and firewall rules.

### Step 2: Open the Live Topology in GNS3
* **Option A (Fastest — Web UI):** Open your browser and go to `http://<GNS3_VM_IP>`. 
* **Option B (GNS3 Desktop GUI):**
  1. Go to **Edit -> Preferences -> Server -> Main server**.
  2. Uncheck **Enable local server** and uncheck **Enable authentication**.
  3. Set **Host** to `<GNS3_VM_IP>` and **Port** to `80`, then click **Apply -> OK**.
  4. Go to **File -> Open project** and open **`SecureChain-Warehouse-IaC`**.

> **Console Tip:** When opening a terminal on any node in GNS3 GUI, always right-click the node and select **`Auxiliary console`** (not standard `Console`). Use `/usr/bin/nc` instead of `nc` inside `Auxiliary console` to avoid BusyBox's limited `nc` binary.

---

## 5. Verification, Attack Scenarios & Quarantine Testing

SSH into the GNS3 VM (`ssh gns3@<GNS3_VM_IP>`) and navigate to the project directory:
```bash
export PATH="$HOME/.local/bin:$PATH"
cd ~/securechain-network-iac
```

### A. Run Automated Verification Suite (Tests A–G)
```bash
ansible-playbook -i ansible/inventory/hosts.yml ansible/playbooks/verify.yml
```
Verifies OSPF adjacency (`Full`), VRRP `MASTER` VIPs, IoT-to-MQTT allow, IoT-to-OT/WAN block, Server-to-PLC Modbus (`502`) & WAN NAT allow, Corporate-to-OT block, and Guest-to-Internal block.

### B. Run Attack Scenarios (A–E) from `Rogue-Sensor`
```bash
# Scenario A: Unauthorized Modbus TCP write attempt (VLAN 30 -> VLAN 40) [BLOCKED]
./scripts/exec_node.sh Rogue-Sensor /usr/local/bin/python3 /opt/sim_scripts/rogue_attacker.py --scenario A

# Scenario B: MQTT Connection Flood (120 rapid TCP/1883 connections)
./scripts/exec_node.sh Rogue-Sensor /usr/local/bin/python3 /opt/sim_scripts/rogue_attacker.py --scenario B

# Scenario C: OT Network Reconnaissance (Nmap port scan on 10.20.40.10-12) [FILTERED]
./scripts/exec_node.sh Rogue-Sensor /usr/local/bin/python3 /opt/sim_scripts/rogue_attacker.py --scenario C

# Scenario D: Spoofed Zero-Stock MQTT Telemetry (stock_count=0)
./scripts/exec_node.sh Rogue-Sensor /usr/local/bin/python3 /opt/sim_scripts/rogue_attacker.py --scenario D

# Scenario E: Unknown Device / Rogue Gratuitous ARP in VLAN 30
./scripts/exec_node.sh Rogue-Sensor /usr/local/bin/python3 /opt/sim_scripts/rogue_attacker.py --scenario E
```

### C. Automated Quarantine & Critical-Node Allowlist
```bash
cd ~/securechain-network-iac/ansible

# 1. Isolate Rogue-Sensor via Core Firewall ACL (@quarantine_ips)
ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
  -e "target_ip=10.20.30.45 mode=acl action=isolate audit_id=DEMO-ACL"

# 2. Release Rogue-Sensor from ACL Quarantine
ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
  -e "target_ip=10.20.30.45 mode=acl action=release audit_id=DEMO-ACL"

# 3. Isolate Rogue-Sensor via L2 Switch Port Move to VLAN 99 (Switch8:eth3)
ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
  -e "target_ip=10.20.30.45 mode=vlan switch_host=Switch8 switch_port=eth3 action=isolate audit_id=DEMO-VLAN99"

# 4. Release Switch8:eth3 back to VLAN 30
ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
  -e "target_ip=10.20.30.45 mode=vlan switch_host=Switch8 switch_port=eth3 action=release audit_id=DEMO-VLAN99"

# 5. Test Critical-Node Allowlist Guardrail (MUST FAIL with PROTECTED_NODE)
ansible-playbook -i inventory/hosts.yml playbooks/quarantine.yml \
  -e "target_ip=10.20.40.10 mode=acl action=isolate audit_id=TEST-GUARD"

# View Quarantine Audit Log
cat /tmp/securechain_quarantine_audit.log
```

---

## 6. Team Integration Handoff

* **SOC Team (Security Onion / Suricata / Zeek):**
  * **Reserved Ports:** `Multilayer_Switch0:eth9` is free for SPAN/Port Mirroring, and `Switch4:eth3` (VLAN 90) is free for Security Onion management.
  * **PCAP Generation:** Capture live normal + attack traffic on `Multilayer_Switch0` via `tcpdump -i br0 -w /tmp/securechain_demo.pcap` for offline Suricata/Zeek rule tuning.