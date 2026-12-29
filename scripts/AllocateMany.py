import requests
import yaml
from config import URL, HEADERS

VID_MIN, VID_MAX = 30, 3000

def next_free_vid(used):
    for vid in range(VID_MIN, VID_MAX + 1):
        if vid not in used:
            return vid
    raise RuntimeError("No free VLAN IDs available")

with open("networks.yml") as f:
    networks = yaml.safe_load(f)["networks"]

resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, params={"limit": 0})
resp.raise_for_status()
vlans = resp.json()["results"]

used_vlans = {v["vid"] for v in vlans}
by_name = {v["name"]: v for v in vlans}

resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS, params={"limit": 0})
resp.raise_for_status()
prefixes = resp.json()["results"]

by_key = {p["description"]: p for p in prefixes}
parent_id = next(p["id"] for p in prefixes if p["prefix"] == "10.10.0.0/16")


for net in networks:
    name = net["vlan_name"]
    if name in by_name:
        print(f"VLAN '{name}' already exists with VID {by_name[name]['vid']}")
    else:
        vid = next_free_vid(used_vlans)
        used_vlans.add(vid)
        resp = requests.post(
            f"{URL}/ipam/vlans/", 
            headers=HEADERS, 
            json={
                "vid": vid,
                "name": name,
                "status": {"name": "Active"},
                "description": f"VLAN for {net['key']}"
            }
        )
        resp.raise_for_status()
        by_name[name] = resp.json()
        print(f"Created VLAN '{name}' with VID {vid}")

    key = net["key"]
    vlan_id = by_name[name]["id"]
    if key in by_key:
        prefix = by_key[key]
        print(f"Prefix for '{key}' already exists: {prefix['prefix']}")
        if not prefix["vlan"] or prefix["vlan"]["id"] !=vlan_id:
            print(f"WARNING: '{key}' is not linked to vlan '{name}'")
    else:
        resp = requests.post(
            f"{URL}/ipam/prefixes/{parent_id}/available-prefixes/",
            headers=HEADERS,
            json={
                "prefix_length": 24,
                "status": {"name": "Active"},
                "description": key,
                "vlan": vlan_id,
            },
        )
        resp.raise_for_status()
        prefix = resp.json()
        by_key[key] = prefix
        print(f"Allocate {prefix['prefix']} for '{key}'")

    resp = requests.get(
        f"{URL}/ipam/ip-addresses/",
        headers=HEADERS,
        params={"parent": prefix["id"], "limit": 0},
    )
    resp.raise_for_status()
    gateways = [ip for ip in resp.json()["results"] if ip["description"] == "Gateway"]

    if gateways:
        print(f"Gateway for '{key}' already exists: {gateways[0]['address']}")
    else:
        resp = requests.post(
            f"{URL}/ipam/prefixes/{prefix['id']}/available-ips/",
            headers=HEADERS,
            json={"status": {"name": "Active"}, "description": "Gateway"},
        )
        resp.raise_for_status()
        print(f"Reserved gateway {resp.json()['address']} for '{key}'")
