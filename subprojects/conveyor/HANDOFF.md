# HANDOFF — Conveyor (`dh-plus-to-eth-plc`)

> Authoritative current state for sub-project `conveyor`.
> **Parent Handoff:** `../../HANDOFF.md`
> **Last Updated:** 2026-12-29

## 1. Objective & Scope
- **Summary:** Conveyor PLC migration from DH+ to Ethernet — **first / pilot** line for the parent Poly migration. Scope (stated 2026-12-29): PLC-to-PLC MSG + HMI data to Ethernet on a 5/80E; conveyor PLC itself needs no DH+ connections, field connections stay. Baseline: `../../docs/01-baseline-inventory.md`.
- **Done Looks Like:**
  - [ ] Conveyor PLC(s) inventoried and `VERIFIED` (catalog, firmware, DH+ station/baud, .RSS backup restore-tested)
  - [ ] Every PLC-to-PLC MSG and HMI read/write mapped from DH+ to Ethernet
  - [ ] Pilot cut over in the first downtime window with factory-manager rollback authority and signed acceptance

## 2. Current Verified State
- **Status:** Pilot gates answered 2026-12-29 as `STATED` (unverified on site). First downtime window in one week from 2026-12-29 (≈2027-01-05, exact date/time TBD).
- **Confirmed Working:**
  - Sub-project workspace created at `/home/aeize/Projects/dh-plus-to-eth-plc/subprojects/conveyor`.
  - Stated pilot facts: PLC-to-PLC MSG + HMI only; no DH+ needed by conveyor PLC itself, field connections stay; RSLinx + live data + backups on factory PC; switch already up/configured, unmanaged; owner = user, factory manager calls rollback.
- **In Progress / Not Yet Verified:**
  - Conveyor PLC count/catalog/firmware, DH+ station/baud and node list, MSG/HMI list, RSLogix 5 version, backup path + restore test, subnet/IP range — see `../../docs/01-baseline-inventory.md` §1–§6.

## 3. Immediate Next Steps (In Order)
1. Collect evidence in `../../docs/01-baseline-inventory.md` §6: factory PC (RSLinx/RSLogix 5 versions, backup path, restore-test one .RSS), then conveyor PLC identity/DH+ settings, MSG/HMI list, subnet/IP.
2. Write conveyor MSG/HMI map and ladder baseline; draw current DH+ and target Ethernet schemes (mark `UNVERIFIED` until §1 rows are verified).
3. Confirm exact downtime date/time and fill `RUNBOOK.md` cutover + rollback stop criteria (factory manager decides rollback).

## 4. Blockers & Open Questions
- PLC identity/DH+ settings and MSG/HMI list are `UNKNOWN`; a single unlisted DH+ dependent (ASB/remote chassis) would reopen the "no DH+ needed" answer.
- Exact first downtime date/time and rollback stop criteria unconfirmed.

## 5. Recent Session Log
- **2026-12-29:** Sub-project initialized under `dh-plus-to-eth-plc`.
- **2026-12-29:** Declared pilot. Stated (unverified): PLC-to-PLC MSG + HMI only; no DH+ needed by PLC itself, field connections stay; RSLinx/live data/backups on factory PC; unmanaged switch up; owner = user, first window in one week (≈2027-01-05, exact TBD), factory manager calls rollback. Evidence checklist: `../../docs/01-baseline-inventory.md` §6.
