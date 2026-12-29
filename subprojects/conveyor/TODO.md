# TODO — Conveyor (`dh-plus-to-eth-plc`)

## Now (Active)
- [x] 2026-12-29 — Pilot gates answered as STATED (MSG + HMI only, no DH+ needed by PLC itself, RSLinx/backups on factory PC, unmanaged switch, owner/rollback/window) — see `../../docs/01-baseline-inventory.md`
- [ ] Collect pilot evidence: factory PC versions + backup path + restore-test one .RSS; conveyor PLC catalog/firmware/DH+ station-baud; DH+ node list; MSG/HMI list; subnet/IP
- [ ] Write conveyor MSG/HMI map + ladder baseline; draw current DH+ and target Ethernet schemes
- [ ] Confirm exact downtime date/time; fill `RUNBOOK.md` cutover + rollback stop criteria (factory manager decides)
- [ ] Link related systems in Obsidian (`/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc/conveyor.md`)

## Next
- [ ] Pilot cutover in first downtime window (one week from 2026-12-29), then signed acceptance
- [ ] Replicate pilot pattern to next Poly line only after acceptance

## Done
- [x] 2026-12-29 — Scaffolded sub-project under `dh-plus-to-eth-plc`
