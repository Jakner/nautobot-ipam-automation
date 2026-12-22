# Notes (private)

## Lessons learned

- **VLAN IDs are not unique by default.** Without a VLAN Group, Nautobot accepts duplicate VIDs. My first seed script created duplicates on every run, so I added a check before each create.
- **Allocation is not idempotent by default.** `available-prefixes` returns a new prefix on every call. I tag each allocation with a request key and check for it before allocating.
- **Dependencies block deletes.** Deleting a VLAN linked to a prefix returns `409 Conflict`, and bulk deletes are atomic. The delete script unlinks dependencies first.
- **Read the API, don't guess.** Filtering prefixes by `description` returned `400 Unknown filter field` in my version. The generic `q` search plus an exact match in Python solved it. The interactive docs at `/api/docs/` list the filters each endpoint accepts.

## Next steps

- Push the allocated VLAN to Cisco Nexus switches with Ansible (`cisco.nxos.nxos_vlans`, `state: merged`, run with `--check --diff` first).
- Run the scripts from a GitLab CI/CD pipeline: validate, plan, approve, apply.
- Move the request key from the description to a tag or custom field.
