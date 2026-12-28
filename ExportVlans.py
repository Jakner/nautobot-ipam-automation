import sys
import json
import requests
from config import URL, HEADERS



resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, 
params={"limit": 1000})
resp.raise_for_status()

vlans = []
for v in resp.json()["results"]:
    vlans.append({
        "vlan_id": v["vid"],
        "name": v["name"],
    })

# Safety check: these VLANs must always exist in the source of truth
REQUIRED_VLANS = [1, 10, 20]

expoted = [v["vlan_id"] for v in vlans]
for r in REQUIRED_VLANS:
    if r not in expoted:
        print(f"Error: Required VLAN {r} not found in Nautobot")
        sys.exit(1)

with open("vlans.json", "w") as f:
    json.dump({"vlans": vlans}, f, indent=2)

print(f"{len(vlans)} VLANs exported")