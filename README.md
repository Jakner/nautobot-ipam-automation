# Nautobot IPAM Automation

Python scripts that integrate with **Nautobot IPAM** through the REST API: reading and writing prefixes, IP addresses and VLANs, the way a network-as-code pipeline would.

Built and tested in a local lab (Nautobot running in Docker).

## Why

In a network automation pipeline, scripts should never hardcode IPs or VLANs. They ask the **source of truth** (Nautobot) what is free, allocate it there, and only then deploy the configuration. These scripts cover that cycle: create, read, allocate, link and delete.

## Scripts

| Script | What it does |
|---|---|
| `config.py` | Loads the Nautobot URL and API token from `.env` and builds the request headers |
| `seed.py` | Creates lab prefixes and VLANs. Idempotent: skips objects that already exist |
| `ScanNautobot.py` | Reads IPAM and finds the next free /24 inside `10.10.0.0/16` and the next free VLAN ID |
| `Allocate.py` | Allocates a /24 for a request, reserves the gateway and links a VLAN. Idempotent: re-runs reuse what the request already has |
| `LinkVlan.py` | Links an existing VLAN to an existing prefix |
| `DeleteVlan.py` | Deletes a VLAN by ID, unlinking dependent prefixes first, with confirmation |
| `DeletePrefixes.py` | Removes duplicate prefixes created for the same request, keeping the first |

## Setup

1. Run Nautobot locally (Docker).
2. Install the dependencies:
   ```
   python3 -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your values:
   ```
   NAUTOBOT_URL=http://localhost:8080/api
   NAUTOBOT_TOKEN=your_token_here
   ```
4. Seed the lab data:
   ```
   python3 seed.py
   ```

## Usage

Find the next free prefix and VLAN:
```
$ python3 ScanNautobot.py
Next free prefix: 10.10.3.0/24
Gateway address: 10.10.3.1
Next free VLAN: 33
```

Allocate resources for a request. Running it a second time changes nothing:
```
$ python3 Allocate.py
Existing prefix found: 10.10.3.0/24
VLAN already linked to 10.10.3.0/24
```

Link a VLAN to a prefix:
```
$ python3 LinkVlan.py 10.10.1.0/24 31
```

Delete a VLAN (asks for confirmation):
```
$ python3 DeleteVlan.py 33
```

## Design principles

- **IPAM as the source of truth.** Scripts never hardcode IPs. They read Nautobot, and allocation is done by Nautobot itself (`available-prefixes`, `available-ips`), which avoids two runs taking the same network.
- **Idempotency.** Every script that writes checks first. Running it once or ten times gives the same result.
- **Fail loudly.** Every API call is followed by `raise_for_status()`, so errors show the real API message instead of a confusing `KeyError`.
- **Secrets out of the code.** The token lives in `.env`, which is ignored by Git. Only `.env.example` is committed.
