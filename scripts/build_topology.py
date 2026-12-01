#!/usr/bin/env python3
"""
SecureChain GNS3 Topology Builder 

"""

import argparse
import os
import sys
import time
import requests


PROJECT_NAME = "SecureChain-Warehouse-IaC"

# (x, y, width, height, color, label)
ZONE_BOXES = [
    (-860, -340, 310, 140, "#808080", "Quarantine - VLAN 99 (10.20.99.0/24)"),
    (-890, -140, 340, 180, "#6666cc", "Voice - VLAN 70 (10.20.70.0/24)"),
    (-890, 90, 340, 210, "#4caf50", "Servers - VLAN 10 (10.20.10.0/24)"),
    (-430, 310, 360, 230, "#ff9800", "Corporate Users - VLAN 20 (10.20.20.0/24)"),
    (-470, 580, 320, 210, "#9c27b0", "Corporate Wireless - VLAN 50 (10.20.50.0/24)"),
    (-110, 600, 290, 190, "#00bcd4", "Guest Wireless - VLAN 60 (10.20.60.0/24)"),
    (250, 310, 560, 280, "#7e57c2", "IoT Devices - VLAN 30 (10.20.30.0/24)"),
    (420, 30, 330, 210, "#c62828", "OT Devices - VLAN 40 (10.20.40.0/24)"),
    (380, -290, 300, 170, "#e91e63", "Management - VLAN 90 (10.20.90.0/24)"),
]


# (name, template, x, y, symbol)
NODES = [
    # WAN & Edge 
    ("ISP-Router", "SecureChain-FRR", -80, -350, ":/symbols/classic/router.svg"),
    ("Switch2", "SecureChain-L2Switch", -80, -230, ":/symbols/classic/ethernet_switch.svg"),
    ("EdgeRouter1", "SecureChain-FRR", -240, -130, ":/symbols/classic/router.svg"),
    ("EdgeRouter2", "SecureChain-FRR", 80, -130, ":/symbols/classic/router.svg"),

    # Core L3 Multilayer Switches
    ("Multilayer_Switch0", "SecureChain-FRR", -280, 90, ":/symbols/classic/multilayer_switch.svg"),
    ("Multilayer_Switch1", "SecureChain-FRR", 210, 110, ":/symbols/classic/multilayer_switch.svg"),

    # Voice (VLAN 70)
    ("Switch3", "SecureChain-L2Switch", -600, -45, ":/symbols/classic/ethernet_switch.svg"),
    ("IP-Phone0", "SecureChain-SimNode", -760, -10, ":/symbols/classic/computer.svg"),
    ("Home-VoIP1", "SecureChain-SimNode", -700, -95, ":/symbols/classic/computer.svg"),
    ("Emergency-Phone", "SecureChain-SimNode", -840, -95, ":/symbols/classic/computer.svg"),

    # Servers (VLAN 10)
    ("Switch1", "SecureChain-L2Switch", -610, 185, ":/symbols/classic/ethernet_switch.svg"),
    ("Backup-Server", "SecureChain-SimNode", -810, 125, ":/symbols/classic/server.svg"),
    ("Ansible-Control", "SecureChain-SimNode", -830, 195, ":/symbols/classic/server.svg"),
    ("MQTT-Broker", "SecureChain-MQTTBroker", -765, 250, ":/symbols/classic/server.svg"),

    # Corporate Users (VLAN 20)
    ("Switch0", "SecureChain-L2Switch", -255, 390, ":/symbols/classic/ethernet_switch.svg"),
    ("IT-PC", "SecureChain-SimNode", -395, 455, ":/symbols/classic/computer.svg"),
    ("HR-PC", "SecureChain-SimNode", -340, 485, ":/symbols/classic/computer.svg"),
    ("PC1", "SecureChain-SimNode", -280, 495, ":/symbols/classic/computer.svg"),
    ("PC2", "SecureChain-SimNode", -125, 395, ":/symbols/classic/computer.svg"),
    ("Printer0", "SecureChain-SimNode", -140, 470, ":/symbols/classic/computer.svg"),

    # Corporate Wireless (VLAN 50)
    ("AP0-Corp", "SecureChain-L2Switch", -260, 625, ":/symbols/classic/ethernet_switch.svg"),
    ("Laptop0", "SecureChain-SimNode", -390, 670, ":/symbols/classic/computer.svg"),
    ("Smartphone4", "SecureChain-SimNode", -310, 720, ":/symbols/classic/computer.svg"),
    ("Tablet-PC0", "SecureChain-SimNode", -200, 720, ":/symbols/classic/computer.svg"),

    # Guest Wireless (VLAN 60)
    ("AP1-Guest", "SecureChain-L2Switch", -20, 710, ":/symbols/classic/ethernet_switch.svg"),
    ("Smartphone3", "SecureChain-SimNode", 100, 700, ":/symbols/classic/computer.svg"),

    # IoT Devices (VLAN 30)
    ("Switch8", "SecureChain-L2Switch", 300, 420, ":/symbols/classic/ethernet_switch.svg"),
    ("Home-Gateway1", "SecureChain-L2Switch", 440, 420, ":/symbols/classic/ethernet_switch.svg"),
    ("SBC0-Sensors", "SecureChain-SimNode", 580, 420, ":/symbols/classic/computer.svg"),
    ("Inventory-Scanner", "SecureChain-SimNode", 720, 355, ":/symbols/classic/computer.svg"),
    ("Truck-Tracker", "SecureChain-SimNode", 720, 445, ":/symbols/classic/computer.svg"),
    ("Rogue-Sensor", "SecureChain-SimNode", 580, 520, ":/symbols/classic/computer.svg"),

    # OT Devices (VLAN 40)
    ("Switch6", "SecureChain-L2Switch", 460, 100, ":/symbols/classic/ethernet_switch.svg"),
    ("Filling-Line-PLC", "SecureChain-SimNode", 620, 80, ":/symbols/classic/computer.svg"),
    ("Packing-Station", "SecureChain-SimNode", 610, 175, ":/symbols/classic/computer.svg"),

    # Management (VLAN 90)
    ("Switch4", "SecureChain-L2Switch", 440, -195, ":/symbols/classic/ethernet_switch.svg"),
    ("Management-PC", "SecureChain-SimNode", 575, -245, ":/symbols/classic/computer.svg"),
]


DATA_LINKS = [
    # WAN & Edge (ISP-Router port 0 / eth0 stays free for future AWS Cloud connection)
    ("ISP-Router", 1, "Switch2", 0),
    ("Switch2", 1, "EdgeRouter1", 0),
    ("Switch2", 2, "EdgeRouter2", 0),

    # Edge <-> Core MLS Full Mesh
    ("EdgeRouter1", 1, "Multilayer_Switch0", 0),
    ("EdgeRouter1", 2, "Multilayer_Switch1", 0),
    ("EdgeRouter2", 1, "Multilayer_Switch0", 1),
    ("EdgeRouter2", 2, "Multilayer_Switch1", 1),

    # Core Inter-Switch Trunk
    ("Multilayer_Switch0", 2, "Multilayer_Switch1", 2),

    # Core MLS <-> Dual-Homed Access Switches
    ("Multilayer_Switch0", 3, "Switch1", 0),
    ("Multilayer_Switch1", 3, "Switch1", 1),

    ("Multilayer_Switch0", 4, "Switch0", 0),
    ("Multilayer_Switch1", 4, "Switch0", 1),

    ("Multilayer_Switch0", 5, "Switch8", 0),
    ("Multilayer_Switch1", 5, "Switch8", 1),

    ("Multilayer_Switch0", 6, "Switch6", 0),
    ("Multilayer_Switch1", 6, "Switch6", 1),

    ("Multilayer_Switch0", 7, "Switch3", 0),
    ("Multilayer_Switch1", 7, "Switch3", 1),

    ("Multilayer_Switch0", 8, "Switch4", 0),
    ("Multilayer_Switch1", 8, "Switch4", 1),

    # VLAN 10 Servers
    ("Switch1", 2, "Backup-Server", 0),
    ("Switch1", 3, "Ansible-Control", 0),
    ("Switch1", 4, "MQTT-Broker", 0),

    # VLAN 20 Corporate Users + Wireless AP Trunks
    ("Switch0", 2, "IT-PC", 0),
    ("Switch0", 3, "HR-PC", 0),
    ("Switch0", 4, "PC1", 0),
    ("Switch0", 5, "PC2", 0),
    ("Switch0", 6, "Printer0", 0),
    ("Switch0", 7, "AP0-Corp", 0),
    ("Switch0", 8, "AP1-Guest", 0),

    # VLAN 50 Corporate Wireless
    ("AP0-Corp", 1, "Laptop0", 0),
    ("AP0-Corp", 2, "Smartphone4", 0),
    ("AP0-Corp", 3, "Tablet-PC0", 0),

    # VLAN 60 Guest Wireless
    ("AP1-Guest", 1, "Smartphone3", 0),

    # VLAN 30 IoT Devices
    ("Switch8", 2, "Home-Gateway1", 0),
    ("Switch8", 3, "Rogue-Sensor", 0),
    ("Home-Gateway1", 1, "SBC0-Sensors", 0),
    ("Home-Gateway1", 2, "Inventory-Scanner", 0),
    ("Home-Gateway1", 3, "Truck-Tracker", 0),

    # VLAN 40 OT Devices
    ("Switch6", 2, "Filling-Line-PLC", 0),
    ("Switch6", 3, "Packing-Station", 0),

    # VLAN 70 Voice
    ("Switch3", 2, "IP-Phone0", 0),
    ("Switch3", 3, "Home-VoIP1", 0),
    ("Switch3", 4, "Emergency-Phone", 0),

    # VLAN 90 Management
    ("Switch4", 2, "Management-PC", 0),
]


class GNS3Client:
    def __init__(self, server_url: str, compute_id: str):
        self.server = server_url.rstrip("/")
        self.compute_id = compute_id
        self.session = requests.Session()

    def _check(self, method: str, path: str, r: requests.Response):
        if not r.ok:
            print(f"[GNS3 API ERROR] {method} {path} -> HTTP {r.status_code}")
            print(f"[GNS3 API BODY]  {r.text}")
            r.raise_for_status()

    def get(self, path):
        r = self.session.get(f"{self.server}{path}", timeout=30)
        self._check("GET", path, r)
        return r.json()

    def post(self, path, payload=None):
        r = self.session.post(f"{self.server}{path}", json=payload or {}, timeout=120)
        self._check("POST", path, r)
        return r.json() if r.text else {}

    def put(self, path, payload):
        r = self.session.put(f"{self.server}{path}", json=payload, timeout=30)
        self._check("PUT", path, r)
        return r.json()

    def delete(self, path):
        r = self.session.delete(f"{self.server}{path}", timeout=60)
        self._check("DELETE", path, r)


def get_port_endpoint(node: dict, idx: int) -> dict:
    ports = node.get("ports", [])
    if idx < len(ports):
        p = ports[idx]
        return {
            "node_id": node["node_id"],
            "adapter_number": p["adapter_number"],
            "port_number": p["port_number"],
        }
    raise RuntimeError(
        f"Node '{node.get('name')}' only has {len(ports)} ports, cannot wire index {idx}."
    )


def create_drawings(client: GNS3Client, project_id: str):
    for x, y, w, h, color, label in ZONE_BOXES:
        svg_box = (
            f'<svg width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#ffffff" fill-opacity="0.06" '
            f'stroke="{color}" stroke-width="2" rx="6" ry="6"/>'
            f'</svg>'
        )
        client.post(f"/v2/projects/{project_id}/drawings", {"svg": svg_box, "x": x, "y": y, "z": 0})

        svg_text = (
            f'<svg width="{w}" height="28">'
            f'<text font-family="Sans Serif" font-size="11" font-weight="bold" '
            f'fill="{color}" x="8" y="18">{label}</text>'
            f'</svg>'
        )
        client.post(f"/v2/projects/{project_id}/drawings", {"svg": svg_text, "x": x, "y": y - 2, "z": 2})


def generate_ansible_inventory(cid_by_name: dict, inv_path: str):
    """Generates ansible/inventory/hosts.yml bound directly to live GNS3 Docker container IDs."""
    def cid(name):
        if name not in cid_by_name or not cid_by_name[name]:
            raise RuntimeError(f"Missing active container_id for GNS3 node '{name}'")
        return cid_by_name[name]

    content = f"""---
all:
  vars:
    ansible_connection: community.docker.docker
    ansible_user: root
  children:
    frr_routers:
      vars:
        ansible_python_interpreter: /usr/bin/python3
      children:
        frr_isp:
          hosts:
            ISP-Router:
              ansible_host: "{cid('ISP-Router')}"
              customer_link_ip: 198.51.100.1/29
              wan_test_ip: 203.0.113.10/32

        frr_edge:
          hosts:
            EdgeRouter1:
              ansible_host: "{cid('EdgeRouter1')}"
              router_id: 10.255.0.11
              wan_ip: 198.51.100.2/29
              wan_gw: 198.51.100.1
              mls0_ip: 10.255.1.1/30
              mls1_ip: 10.255.1.5/30
              wg_port: 51820
              ospf_default_metric: 10
            EdgeRouter2:
              ansible_host: "{cid('EdgeRouter2')}"
              router_id: 10.255.0.12
              wan_ip: 198.51.100.3/29
              wan_gw: 198.51.100.1
              mls0_ip: 10.255.1.9/30
              mls1_ip: 10.255.1.13/30
              wg_port: 51821
              ospf_default_metric: 20

        frr_core_mls:
          hosts:
            Multilayer_Switch0:
              ansible_host: "{cid('Multilayer_Switch0')}"
              router_id: 10.255.0.21
              er1_ip: 10.255.1.2/30
              er2_ip: 10.255.1.10/30
              svi_octet: 2
              peer_svi_octet: 3
              vrrp_state: MASTER
              vrrp_priority: 200
              stp_priority: 4096
              ospf_cost: 10
            Multilayer_Switch1:
              ansible_host: "{cid('Multilayer_Switch1')}"
              router_id: 10.255.0.22
              er1_ip: 10.255.1.6/30
              er2_ip: 10.255.1.14/30
              svi_octet: 3
              peer_svi_octet: 2
              vrrp_state: BACKUP
              vrrp_priority: 100
              stp_priority: 8192
              ospf_cost: 100

    l2_switches:
      vars:
        ansible_python_interpreter: /usr/bin/python3
      hosts:
        Switch2:
          ansible_host: "{cid('Switch2')}"
          vlan_filtering: false
          stp_priority: 32768
          flat_ports: [eth0, eth1, eth2]
          trunk_ports: []
          access_ports: []

        Switch1:
          ansible_host: "{cid('Switch1')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [10, 99] }}
            - {{ iface: eth1, vlans: [10, 99] }}
          access_ports:
            - {{ iface: eth2, vlan: 10 }}
            - {{ iface: eth3, vlan: 10 }}
            - {{ iface: eth4, vlan: 10 }}

        Switch0:
          ansible_host: "{cid('Switch0')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [20, 50, 60, 99] }}
            - {{ iface: eth1, vlans: [20, 50, 60, 99] }}
            - {{ iface: eth7, vlans: [50, 99] }}
            - {{ iface: eth8, vlans: [60, 99] }}
          access_ports:
            - {{ iface: eth2, vlan: 20 }}
            - {{ iface: eth3, vlan: 20 }}
            - {{ iface: eth4, vlan: 20 }}
            - {{ iface: eth5, vlan: 20 }}
            - {{ iface: eth6, vlan: 20 }}

        Switch8:
          ansible_host: "{cid('Switch8')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [30, 99] }}
            - {{ iface: eth1, vlans: [30, 99] }}
            - {{ iface: eth2, vlans: [30, 99] }}
          access_ports:
            - {{ iface: eth3, vlan: 30 }}

        Switch6:
          ansible_host: "{cid('Switch6')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [40, 99] }}
            - {{ iface: eth1, vlans: [40, 99] }}
          access_ports:
            - {{ iface: eth2, vlan: 40 }}
            - {{ iface: eth3, vlan: 40 }}

        Switch3:
          ansible_host: "{cid('Switch3')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [70, 99] }}
            - {{ iface: eth1, vlans: [70, 99] }}
          access_ports:
            - {{ iface: eth2, vlan: 70 }}
            - {{ iface: eth3, vlan: 70 }}
            - {{ iface: eth4, vlan: 70 }}

        Switch4:
          ansible_host: "{cid('Switch4')}"
          vlan_filtering: true
          stp_priority: 32768
          trunk_ports:
            - {{ iface: eth0, vlans: [90, 99] }}
            - {{ iface: eth1, vlans: [90, 99] }}
          access_ports:
            - {{ iface: eth2, vlan: 90 }}

        AP0-Corp:
          ansible_host: "{cid('AP0-Corp')}"
          vlan_filtering: true
          stp_priority: 40960
          trunk_ports:
            - {{ iface: eth0, vlans: [50, 99] }}
          access_ports:
            - {{ iface: eth1, vlan: 50 }}
            - {{ iface: eth2, vlan: 50 }}
            - {{ iface: eth3, vlan: 50 }}

        AP1-Guest:
          ansible_host: "{cid('AP1-Guest')}"
          vlan_filtering: true
          stp_priority: 40960
          trunk_ports:
            - {{ iface: eth0, vlans: [60, 99] }}
          access_ports:
            - {{ iface: eth1, vlan: 60 }}

        Home-Gateway1:
          ansible_host: "{cid('Home-Gateway1')}"
          vlan_filtering: true
          stp_priority: 40960
          trunk_ports:
            - {{ iface: eth0, vlans: [30, 99] }}
          access_ports:
            - {{ iface: eth1, vlan: 30 }}
            - {{ iface: eth2, vlan: 30 }}
            - {{ iface: eth3, vlan: 30 }}

    endpoints:
      vars:
        ansible_python_interpreter: /usr/local/bin/python3
      hosts:
        Backup-Server:     {{ ansible_host: "{cid('Backup-Server')}",     host_ip: "10.20.10.10/24", host_gw: "10.20.10.1", node_role: "idle" }}
        Ansible-Control:   {{ ansible_host: "{cid('Ansible-Control')}",   host_ip: "10.20.10.15/24", host_gw: "10.20.10.1", node_role: "idle" }}
        MQTT-Broker:       {{ ansible_host: "{cid('MQTT-Broker')}",       host_ip: "10.20.10.20/24", host_gw: "10.20.10.1", node_role: "mqtt_broker" }}
        IT-PC:             {{ ansible_host: "{cid('IT-PC')}",             host_ip: "10.20.20.10/24", host_gw: "10.20.20.1", node_role: "idle" }}
        HR-PC:             {{ ansible_host: "{cid('HR-PC')}",             host_ip: "10.20.20.11/24", host_gw: "10.20.20.1", node_role: "idle" }}
        PC1:               {{ ansible_host: "{cid('PC1')}",               host_ip: "10.20.20.12/24", host_gw: "10.20.20.1", node_role: "idle" }}
        PC2:               {{ ansible_host: "{cid('PC2')}",               host_ip: "10.20.20.13/24", host_gw: "10.20.20.1", node_role: "idle" }}
        Printer0:          {{ ansible_host: "{cid('Printer0')}",          host_ip: "10.20.20.20/24", host_gw: "10.20.20.1", node_role: "idle" }}
        Laptop0:           {{ ansible_host: "{cid('Laptop0')}",           host_ip: "10.20.50.10/24", host_gw: "10.20.50.1", node_role: "idle" }}
        Smartphone4:       {{ ansible_host: "{cid('Smartphone4')}",       host_ip: "10.20.50.11/24", host_gw: "10.20.50.1", node_role: "idle" }}
        Tablet-PC0:        {{ ansible_host: "{cid('Tablet-PC0')}",        host_ip: "10.20.50.12/24", host_gw: "10.20.50.1", node_role: "idle" }}
        Smartphone3:       {{ ansible_host: "{cid('Smartphone3')}",       host_ip: "10.20.60.10/24", host_gw: "10.20.60.1", node_role: "idle" }}
        SBC0-Sensors:      {{ ansible_host: "{cid('SBC0-Sensors')}",      host_ip: "10.20.30.10/24", host_gw: "10.20.30.1", node_role: "iot_sensors" }}
        Inventory-Scanner: {{ ansible_host: "{cid('Inventory-Scanner')}", host_ip: "10.20.30.11/24", host_gw: "10.20.30.1", node_role: "scanner" }}
        Truck-Tracker:     {{ ansible_host: "{cid('Truck-Tracker')}",     host_ip: "10.20.30.12/24", host_gw: "10.20.30.1", node_role: "tracker" }}
        Rogue-Sensor:      {{ ansible_host: "{cid('Rogue-Sensor')}",      host_ip: "10.20.30.45/24", host_gw: "10.20.30.1", node_role: "rogue" }}
        Filling-Line-PLC:  {{ ansible_host: "{cid('Filling-Line-PLC')}",  host_ip: "10.20.40.10/24", host_gw: "10.20.40.1", node_role: "plc" }}
        Packing-Station:   {{ ansible_host: "{cid('Packing-Station')}",   host_ip: "10.20.40.11/24", host_gw: "10.20.40.1", node_role: "packing" }}
        IP-Phone0:         {{ ansible_host: "{cid('IP-Phone0')}",         host_ip: "10.20.70.10/24", host_gw: "10.20.70.1", node_role: "idle" }}
        Home-VoIP1:        {{ ansible_host: "{cid('Home-VoIP1')}",        host_ip: "10.20.70.11/24", host_gw: "10.20.70.1", node_role: "idle" }}
        Emergency-Phone:   {{ ansible_host: "{cid('Emergency-Phone')}",   host_ip: "10.20.70.12/24", host_gw: "10.20.70.1", node_role: "idle" }}
        Management-PC:     {{ ansible_host: "{cid('Management-PC')}",     host_ip: "10.20.90.10/24", host_gw: "10.20.90.1", node_role: "idle" }}
"""
    os.makedirs(os.path.dirname(inv_path), exist_ok=True)
    with open(inv_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[Ansible] Wrote live Docker container inventory to {inv_path} ({len(cid_by_name)} containers).")


def main():
    parser = argparse.ArgumentParser(description="Build SecureChain GNS3 Topology (Warehouse Network)")
    parser.add_argument("--server", default="http://127.0.0.1:80", help="GNS3 server URL")
    parser.add_argument("--compute", default="local", help="GNS3 compute ID")
    parser.add_argument("--recreate", action="store_true", help="Delete existing project if present")
    args = parser.parse_args()

    client = GNS3Client(args.server, args.compute)

    templates = {t["name"]: t["template_id"] for t in client.get("/v2/templates")}
    required = ["SecureChain-FRR", "SecureChain-L2Switch", "SecureChain-MQTTBroker", "SecureChain-SimNode"]
    for req in required:
        if req not in templates:
            print(f"ERROR: Template '{req}' not found. Run scripts/setup_env.sh first.")
            sys.exit(1)

    projects = client.get("/v2/projects")
    for proj in projects:
        if proj["name"] == PROJECT_NAME:
            if args.recreate:
                print(f"[GNS3] Closing and deleting existing project '{PROJECT_NAME}'...")
                try:
                    client.post(f"/v2/projects/{proj['project_id']}/close")
                except requests.HTTPError:
                    pass
                client.delete(f"/v2/projects/{proj['project_id']}")
            else:
                print(f"ERROR: Project '{PROJECT_NAME}' already exists. Pass --recreate to rebuild.")
                sys.exit(1)

    project = client.post("/v2/projects", {
        "name": PROJECT_NAME,
        "scene_width": 2400,
        "scene_height": 1600,
        "auto_start": False
    })
    project_id = project["project_id"]
    print(f"[GNS3] Created project '{PROJECT_NAME}' ({project_id})")

    create_drawings(client, project_id)

    node_map = {}
    for name, tpl_name, x, y, symbol in NODES:
        tpl_id = templates[tpl_name]
        node = client.post(f"/v2/projects/{project_id}/templates/{tpl_id}", {
            "x": x,
            "y": y,
            "compute_id": args.compute
        })
        expected_adapters = 10 if tpl_name in ("SecureChain-FRR", "SecureChain-L2Switch") else 1
        update_payload = {"name": name, "symbol": symbol}
        if expected_adapters > 1:
            update_payload["properties"] = {"adapters": expected_adapters}

        node = client.put(f"/v2/projects/{project_id}/nodes/{node['node_id']}", update_payload)
        if len(node.get("ports", [])) < expected_adapters:
            node = client.put(
                f"/v2/projects/{project_id}/nodes/{node['node_id']}",
                {"properties": {"adapters": expected_adapters}}
            )

        node_map[name] = node
        print(f"  -> Placed node: {name:20s} ({tpl_name}, ports={len(node.get('ports', []))}) at ({x}, {y})")

    for node_a, port_a, node_b, port_b in DATA_LINKS:
        ep_a = get_port_endpoint(node_map[node_a], port_a)
        ep_b = get_port_endpoint(node_map[node_b], port_b)
        client.post(f"/v2/projects/{project_id}/links", {"nodes": [ep_a, ep_b]})
    print(f"[GNS3] Wired {len(DATA_LINKS)} data-plane links.")

    print(f"[GNS3] Starting all {len(NODES)} lightweight Docker containers...")
    client.post(f"/v2/projects/{project_id}/nodes/start")

    cid_by_name = {}
    for _ in range(30):
        live_nodes = client.get(f"/v2/projects/{project_id}/nodes")
        cid_by_name = {
            n["name"]: n.get("properties", {}).get("container_id", "")
            for n in live_nodes
            if n.get("status") == "started" and n.get("properties", {}).get("container_id")
        }
        if len(cid_by_name) == len(NODES):
            break
        time.sleep(1)

    if len(cid_by_name) != len(NODES):
        missing = [n[0] for n in NODES if n[0] not in cid_by_name]
        raise RuntimeError(f"Some containers did not reach started state: {missing}")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    inv_path = os.path.join(os.path.dirname(script_dir), "ansible", "inventory", "hosts.yml")
    generate_ansible_inventory(cid_by_name, inv_path)

    print(f"[OK] All {len(NODES)} containers are running and mapped for Ansible!")


if __name__ == "__main__":
    main()
