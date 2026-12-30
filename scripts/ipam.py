import requests
import ipaddress
from config import URL, HEADERS


def list_vlans():
    resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, params={"limit": 0})
    resp.raise_for_status()
    return sorted(resp.json()["results"], key=lambda v: v["vid"])


def list_prefixes():
    resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS, params={"limit": 0, "depth": 1})
    resp.raise_for_status()
    return sorted(resp.json()["results"], key=lambda p: ipaddress.ip_network(p["prefix"]))


VID_MIN, VID_MAX = 30, 3000


def next_free_vid(used):
    for vid in range(VID_MIN, VID_MAX + 1):
        if vid not in used:
            return vid
    raise RuntimeError("No free VLAN Ids available")

def normalize_vlan_name(text):
    return text.strip().upper().replace(" ", "_").replace("-", "_")

def find_or_create_vlan(name, key):
    vlans = list_vlans()
    for v in vlans:
        if v["name"] == name:
            return v

    vid = next_free_vid({vlan["vid"] for vlan in vlans})
    resp = requests.post(f"{URL}/ipam/vlans/", headers=HEADERS, json={
        "vid": vid,
        "name": name,
        "status": {"name": "Active"},
        "description": f"VLAN for {key}",
    })
    resp.raise_for_status()
    return resp.json()

PARENT_PREFIX = "10.10.0.0/16"

def find_or_create_prefix(key, vlan_id):
    prefixes = list_prefixes()
    for p in prefixes:
        if p["description"].lower() == key.lower():
            if not p["vlan"] or p["vlan"]["id"] != vlan_id:
                raise ValueError(f"'{key}' already exists with another VLAN")
            return p

    parent_id = next(p["id"] for p in prefixes if p["prefix"] == PARENT_PREFIX)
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
    return resp.json()

def find_or_create_gateway(prefix_id):
    resp = requests.get(f"{URL}/ipam/ip-addresses/", headers=HEADERS,
                        params={"parent": prefix_id, "limit": 0})
    resp.raise_for_status()
    for ip in resp.json()["results"]:
        if ip["description"] == "Gateway":
            return ip

    resp = requests.post(f"{URL}/ipam/prefixes/{prefix_id}/available-ips/",
                         headers=HEADERS,
                         json={"status": {"name": "Active"}, "description": "Gateway"})
    resp.raise_for_status()
    return resp.json()

def check_request(key, vlan_name):
    for p in list_prefixes():
        if p["description"].lower() == key.lower():
            if not p["vlan"] or p["vlan"]["name"] != vlan_name:
                raise ValueError(f"'{key}' already exists with another VLAN")

