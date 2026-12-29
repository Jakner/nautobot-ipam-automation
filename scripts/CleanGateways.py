import ipaddress
import sys
import requests
from config import URL, HEADERS

# Without --apply, the script only shows what it would delete
apply = "--apply" in sys.argv

resp = requests.get(f"{URL}/ipam/ip-addresses/", headers=HEADERS, params={"limit": 0})
resp.raise_for_status()

# Group the gateways by network
by_network = {}
for ip in resp.json()["results"]:
    if ip["description"] == "Gateway":
        network = ipaddress.ip_interface(ip["address"]).network
        by_network.setdefault(network, []).append(ip)

total = 0
for network, gateways in by_network.items():
    gateways.sort(key=lambda ip: ipaddress.ip_interface(ip["address"]))
    keep = gateways[0]
    extras = gateways[1:]
    print(f"{network}: keep {keep['address']}, {len(extras)} extra")

    for ip in extras:
        total += 1
        if apply:
            resp = requests.delete(f"{URL}/ipam/ip-addresses/{ip['id']}/", headers=HEADERS)
            resp.raise_for_status()
            print(f"  Deleted {ip['address']}")
        else:
            print(f"  Would delete {ip['address']}")

print(f"Total extra: {total}")