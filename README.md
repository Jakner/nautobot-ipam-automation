# Nautobot IPAM Automation

Python scripts that integrate with Nautobot IPAM through the REST API.

## Scripts
- `seed.py` – creates prefixes and VLANs (idempotent)
- `ScanNautobot.py` – reads IPAM and finds the next free /24 and VLAN
- `Allocate.py` – allocates a prefix, gateway and VLAN for a request (idempotent)
- `LinkVlan.py` – links an existing VLAN to a prefix
- `DeleteVlan.py` – deletes a VLAN, unlinking dependencies first

## Setup
1. Run Nautobot locally (Docker).
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your token.

## Key ideas
- IPAM as the source of truth: scripts never hardcode IPs.
- Idempotency: re-running a script doesn't duplicate data.
- Secrets in `.env`, never in the code.