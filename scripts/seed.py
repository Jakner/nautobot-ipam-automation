import os
import requests
from config import URL, HEADERS

Prefixes = [
    {"prefix": "10.10.0.0/16", "type": "container"},
    {"prefix": "10.10.0.0/24", "type": "network", "description": "mgmt"},
    {"prefix": "10.10.1.0/24", "type": "network", "description": "web"},
    {"prefix": "10.10.2.0/24", "type": "network", "description": "app"},
    {"prefix": "10.10.4.0/24", "type": "network", "description": "db"},
    {"prefix": "10.10.5.0/24", "type": "network", "description": "backup"}
]

for p in Prefixes:
    p["status"] = { "name": "Active"}
    p["namespace"] = { "name": "Global"}
    resp = requests.post(f"{URL}/ipam/prefixes/", headers=HEADERS, json=p)
    print(p["prefix"], resp.status_code, resp.text)


for vid in [33, 34]:
    existe = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, 
                           params={"vid": vid}).json()["count"]
    if existe:
        print(vid, "already exists, skipping...")
        continue

    resp = requests.post(f"{URL}/ipam/vlans/", headers=HEADERS, json={
        "vid": vid,
        "name": f"VLAN{vid}",
        "status": {"name": "Active"},
    })
    print(vid, resp.status_code, resp.text if resp.status_code != 201 else "")