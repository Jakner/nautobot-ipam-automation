import ipaddress
import json
import sys
import requests
import os

token = os.getenv("NAUTOBOT_TOKEN")

resp = requests.get(
    "http://localhost:8080/api/ipam/prefixes/",
    headers={"Authorization": f"Token {token}",
            "accept": "application/json"}
)

data = resp.json()
if len(sys.argv) > 1:
    arquivo = sys.argv[1]
else:
    arquivo = "ipam.json"
try:
    with open(arquivo) as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"File not found :{arquivo}")
    sys.exit(1)
except json.JSONDecodeError:
    print("Invalid JSON file.")
    sys.exit(1)     

parent = ipaddress.ip_network(data["parent"])
used = [ipaddress.ip_network(p["prefix"]) for p in data["used_prefixes"]]
used_vlans = [p["vlan"] for p in data["used_prefixes"]]

vlan = 101
while vlan in used_vlans:
    vlan += 1
next_prefix = None
for subnet in parent.subnets(new_prefix=24):
    if subnet not in used:
        next_prefix = subnet
        break

if next_prefix is None:
    print("No free prefix available.")
else:
    gateway = next (next_prefix.hosts())
    print("Next free prefix:", next_prefix)
    print("Gateway address:", gateway)
    print("Next free VLAN:", vlan)
