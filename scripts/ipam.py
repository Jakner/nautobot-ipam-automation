import requests
import ipaddress
from config import URL, HEADERS

def list_vlans():
    resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, params={"limit": 0})
    resp.raise_for_status()
    return sorted(resp.json()["results"], key=lambda v: v["vid"])

def list_prefixes():
    resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS, params={"limit": 0, "depth": 1 })
    resp.raise_for_status()
    return sorted(resp.json()["results"], key=lambda p: ipaddress.ip_network(p["prefix"]))
