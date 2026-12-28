import os
import requests
from config import URL, HEADERS

# 1 . Busca todos os prefixo pai e pegar o ID

resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS,
                    params={"prefix": "10.10.0.0/16"})
resp.raise_for_status()
parent_id = resp.json()["results"][0]["id"]

# 2. Pedir ao Nautobot o proximo /24 livre

REQUEST_KEY = "default"

resp = requests.get(f"{URL}/ipam/prefixes/", headers=HEADERS,
                    params={"q": REQUEST_KEY, "limit": 0})
resp.raise_for_status()

existing = [p for p in resp.json()["results"] if p["description"] == REQUEST_KEY]

if existing:
    new_prefix = existing[0]
    print("Existing prefix found:", new_prefix["prefix"])
else:
    resp = requests.post(f"{URL}/ipam/prefixes/{parent_id}/available-prefixes/", 
                        headers=HEADERS,
                        json={"prefix_length": 24, 
                                "status": {"name": "Active"},
                                "description": REQUEST_KEY})
    resp.raise_for_status()
    new_prefix = resp.json()
    print("Allocating prefix:", new_prefix["prefix"])

# 3. Reservar o Gateway (primeiro IP Livre do novo prefixo)

resp = requests.post(f"{URL}/ipam/prefixes/{new_prefix['id']}/available-ips/", 
                    headers=HEADERS,
                    json={"status": {"name": "Active"},
                    "description": "Gateway"}
)
resp.raise_for_status()
print("Gateway:", resp.json()["address"])

# 4. Criar a VLAN e associar ao prefixo

if new_prefix.get("vlan"):
    print("Vlan 'VLAN alreeady Linked to", new_prefix["prefix"])
else:
    resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS,
                        params={"limit": 0})
    resp.raise_for_status()
    used_vlans = [v["vid"] for v in resp.json()["results"]]

    vid = 1
    while vid in used_vlans:
        vid += 1


    resp = requests.post(f"{URL}/ipam/vlans/",  
                    headers=HEADERS,
                    json={"vid": vid, 
                    "name": f"default",
                    "status": {"name": "Active"},
                    "description": "VLAN default para prefixo " + new_prefix["prefix"]}
)
    resp.raise_for_status()
    vlan_id = resp.json()["id"]

    resp = requests.patch(f"{URL}/ipam/prefixes/{new_prefix['id']}/",
                    headers=HEADERS,
                    json={"vlan": vlan_id}
)
    resp.raise_for_status() 
    print("VLAN", vid, "Created for prefix", new_prefix['prefix'])