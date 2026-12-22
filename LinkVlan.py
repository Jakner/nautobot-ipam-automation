import sys
import requests
from config import URL, HEADERS

if len(sys.argv) < 3:
    print("Usage: python3 LinkVlan.py <prefix> <vid>")
    sys.exit(1)

prefix_str, vid = sys.argv[1], int(sys.argv[2])

resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS,
                    params={"prefix": prefix_str})
resp.raise_for_status()
prefixes = resp.json()["results"]

resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, params={"vid": vid})
resp.raise_for_status()
vlans = resp.json()["results"]

if not prefixes or not vlans:
    print("Prefix or VLAN not found.")
    sys.exit(1)
if len(vlans) > 1:
    print(f"More than one VLAN {vid} found, fix the duplicates first.")
    sys.exit(1)

prefix, vlan = prefixes[0], vlans[0]

if prefix.get("vlan") and prefix["vlan"]["id"] == vlan["id"]:
    print(f"{prefix_str} already linked to VLAN {vid}.")
    sys.exit(0)

resp = requests.patch(f"{URL}/ipam/prefixes/{prefix['id']}/",
                      headers=HEADERS, json={"vlan": vlan["id"]})
resp.raise_for_status()
print(f"{prefix_str} linked to VLAN {vid}.")