import os
import requests
from config import URL, HEADERS

resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS,
                    params={"q": "app-loja", "limit": 0})
resp.raise_for_status()

dups = [ p for p in resp.json()["results"] if p["description"] == "app-loja" ]

for p in dups:
    print(p["prefix"], p["description"])

extras = [{"id": p["id"]} for p in dups[1:]]   # mantém o primeiro
if extras:
    resp = requests.delete(f"{URL}/ipam/prefixes/", headers=HEADERS, json=extras)
    print("Deleted:", len(extras), resp.status_code)