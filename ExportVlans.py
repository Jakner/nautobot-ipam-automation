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

with open("vlans.json", "w") as f:
    json.dump({"vlans": vlans}, f, indent=2)

print(f"{len(vlans)} VLANs exported")