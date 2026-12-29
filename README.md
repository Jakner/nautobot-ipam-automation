# Network as Code: Nautobot, Ansible and GitLab CI

VLANs are requested in a YAML file, allocated in **Nautobot** (the source of truth) and deployed to a **Cisco Nexus** switch by a **GitLab CI** pipeline, with a manual approval before any change.

Built and tested in a home lab: Nautobot in Docker, Nexus 9300v (NX-OS 10.7) in EVE-NG.

## How it works

```mermaid
flowchart LR
    A[networks.yml] --> B[AllocateMany.py]
    B --> C[(Nautobot)]
    C --> D[validate]
    D --> E[plan]
    E --> F{Manual approval}
    F --> G[apply]
    G --> H[verify]
    G -.-> I[Nexus 9300v]
    H -.-> I
```

1. A new network is one entry in `networks.yml`.
2. `AllocateMany.py` allocates a VLAN, a /24 prefix and a gateway in Nautobot. This step is run by hand for now.
3. The pipeline makes the VLANs on the switch match Nautobot.

| Stage | What it does |
|---|---|
| `validate` | Exports the VLANs from Nautobot and checks the playbook syntax |
| `plan` | Shows the commands that would be sent, without changing the switch |
| `apply` | Configures the VLANs and saves the config, only after manual approval |
| `verify` | Fails if the switch does not match Nautobot or if the config was not saved |

Nautobot always wins: a VLAN created by hand on the switch shows up in `plan` as `no vlan <id>` and is removed by `apply`.

## What I learned: a green pipeline is not proof

In one run, the `apply` job was green and Ansible reported that the config was saved. The switch log said otherwise:

```
%SYSMGR-3-CFGWRITE_FAILED: Configuration copy failed
```

The new VLANs were running but not saved, so a reboot would have erased them. I added the `verify` stage because of this. It compares the running config with the startup config and fails if they are different.

Later the switch was rebuilt from scratch, and the pipeline restored the eight missing VLANs from Nautobot.

## Files

**Pipeline**

| File | What it does |
|---|---|
| `networks.yml` | The list of requested networks |
| `scripts/AllocateMany.py` | Allocates a VLAN, a /24 and a gateway for each request. Re-runs create only what is missing |
| `scripts/ExportVlans.py` | Exports the VLANs from Nautobot to `vlans.json`. Stops if a required VLAN is missing |
| `ansible/hosts.yml` | Ansible inventory |
| `ansible/vlans.yml` | Playbook that configures the VLANs and saves the config |
| `ansible/verify.yml` | Playbook that checks for drift and unsaved config, without changing anything |
| `.gitlab-ci.yml` | Pipeline definition |

**IPAM scripts**

| File | What it does |
|---|---|
| `scripts/config.py` | Loads the Nautobot URL and API token from `.env` |
| `scripts/seed.py` | Creates the lab prefixes and VLANs |
| `scripts/ScanNautobot.py` | Finds the next free /24 inside `10.10.0.0/16` and the next free VLAN ID |
| `scripts/LinkVlan.py` | Links an existing VLAN to an existing prefix |
| `scripts/DeleteVlan.py` | Deletes a VLAN after confirmation, unlinking its prefixes first |
| `scripts/DeletePrefixes.py` | Removes duplicate prefixes of a lab request, keeping the first |
| `scripts/CleanGateways.py` | Removes duplicate gateways, keeping the first of each network. Only lists them unless `--apply` is given |
| `scripts/Allocate.py` | First version, one request at a time. Replaced by `AllocateMany.py`, because each re-run reserves an extra gateway |

## Setup

You need a running Nautobot and a Nexus switch reachable over SSH.

1. Install the dependencies:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m pip install -r requirements.txt ansible-core ansible-pylibssh
   ansible-galaxy collection install cisco.nxos
   ```
2. Copy `.env.example` to `.env` and fill in your values:
   ```
   NAUTOBOT_URL=http://localhost:8080/api
   NAUTOBOT_TOKEN=your_token_here
   NXOS_USER=your_switch_user
   NXOS_PASSWORD=your_switch_password
   ```
3. Set the address of your switch in `ansible/hosts.yml`.
4. Seed the lab data:
   ```
   python3 scripts/seed.py
   ```
5. Register the VLANs that already exist on the switch in Nautobot, and list the ones that must never be removed in `REQUIRED_VLANS` (`scripts/ExportVlans.py`).

For the pipeline, use a GitLab runner with the `mac-lab` tag that can reach both Nautobot and the switch. Set the four variables above, plus `VENV_PATH`, as CI/CD variables. Mask the token and the password.

## Usage

Run every command from the root of the repository.

Request a network by adding it to `networks.yml`:

```yaml
networks:
  - key: app-prod
    vlan_name: APP_PROD
```

Allocate it in Nautobot:

```
$ python3 scripts/AllocateMany.py
Created VLAN 'APP_PROD' with VID 35
Allocate 10.10.9.0/24 for 'app-prod'
Reserved gateway 10.10.9.1/24 for 'app-prod'
```

Running it again changes nothing:

```
$ python3 scripts/AllocateMany.py
VLAN 'APP_PROD' already exists with VID 35
Prefix for 'app-prod' already exists: 10.10.9.0/24
Gateway for 'app-prod' already exists: 10.10.9.1/24
```

Then run the pipeline, review the `plan` and approve the `apply`.

The same steps work locally:

```
set -a; source .env; set +a
python3 scripts/ExportVlans.py
ansible-playbook -i ansible/hosts.yml ansible/vlans.yml --check --diff -v
ansible-playbook -i ansible/hosts.yml ansible/vlans.yml
ansible-playbook -i ansible/hosts.yml ansible/verify.yml
```

## Design principles

- **Nautobot is the source of truth.** The switch follows it, never the other way around.
- **Nautobot picks the network.** Prefixes and gateways come from `available-prefixes` and `available-ips`, so two requests do not get the same address.
- **Safe to re-run.** `AllocateMany.py` checks the VLAN, the prefix and the gateway separately. If a run stops halfway, the next one completes it.
- **Safe to remove.** The playbook deletes VLANs that are not in Nautobot, so `ExportVlans.py` stops the pipeline if a required VLAN is missing from the export.
- **Trust the device, not the tool.** `verify` reads the config back from the switch.
- **Secrets stay out of Git.** They live in `.env` locally and in CI/CD variables on GitLab.
