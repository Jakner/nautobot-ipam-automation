import os 
import ipaddress
import requests
from config import URL, HEADERS

parent = ipaddress.ip_network("10.10.0.0/16")

resp = requests.get(f"{URL}/ipam/prefixes/", 
                    headers=HEADERS,
                    params={"within": str(parent)})
resp.raise_for_status()
data = resp.json()

resp_vlans = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS)
resp_vlans.raise_for_status()

used = [ipaddress.ip_network(p["prefix"]) for p in data["results"]]
used_vlans = [v["vid"] for v in resp_vlans.json()["results"]]

vid = 30
while vid in used_vlans:
    vid += 1
next_prefix = None
for subnet in parent.subnets(new_prefix=24):
    if subnet not in used:
        next_prefix = subnet
        break

if next_prefix is None:
    print("No free prefix available.")
else:
    gateway = next(next_prefix.hosts())
    print("Next free prefix:", next_prefix)
    print("Gateway address:", gateway)
    print("Next free VLAN:", vid)