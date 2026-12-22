import sys
import requests
from config import URL, HEADERS

if len(sys.argv) < 2:
    print("Usage: python3 DeleteVlan.py <vid>")
    sys.exit(1)

vid = int(sys.argv[1])

# 1. buscar a VLAN pelo número
resp = requests.get(f"{URL}/ipam/vlans/", headers=HEADERS, params={"vid": vid})
resp.raise_for_status()
vlans = resp.json()["results"]

if not vlans:
    print(f"VLAN {vid} not found.")
    sys.exit(0)

# 2. mostrar o que foi encontrado
for v in vlans:
    print(f"Found: VLAN {v['vid']} - {v['name']} (id {v['id']})")

# 3. pedir confirmação antes de apagar
answer = input(f"Delete {len(vlans)} VLAN(s)? (y/n): ")
if answer.lower() != "y":
    print("Cancelled.")
    sys.exit(0)

# 4. apagar uma por uma
for v in vlans:
    resp = requests.delete(f"{URL}/ipam/vlans/{v['id']}/", headers=HEADERS)
    print(f"VLAN {v['vid']} ({v['name']}): {resp.status_code}")   # 204 = apagada