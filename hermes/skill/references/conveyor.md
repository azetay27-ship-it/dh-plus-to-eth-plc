# Sub-Project Reference: Conveyor (`conveyor`)

Parent skill: `dh-plus-to-eth-plc`
Local workspace: `/home/aeize/Projects/dh-plus-to-eth-plc/subprojects/conveyor`
Obsidian hub: `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc/conveyor.md`

## Reading Order
1. `/home/aeize/Projects/dh-plus-to-eth-plc/subprojects/conveyor/HANDOFF.md`
2. `/home/aeize/Projects/dh-plus-to-eth-plc/subprojects/conveyor/RUNBOOK.md`
3. `/home/aeize/Projects/dh-plus-to-eth-plc/subprojects/conveyor/DECISIONS.md`

## Scope
Conveyor PLC migration from DH+ to Ethernet — first / pilot line.

## Key Facts, Interfaces & Constraints
- `STATED` 2026-12-29 (unverified on site): what moves is PLC-to-PLC MSG + HMI data only. Conveyor PLC itself needs no DH+ connections; field connections stay. Verify no 1771-ASB / remote chassis / DH+ panel depends on the conveyor PLC before removing DH+.
- `FILE` (from `CONVEYOR.RSP` open, 2026-12-29): PLC5/60, Series A, Revision F, program `CONVEYOR`, 13 program files / 54,785 words + 56 data files / 10,297 words, **39 words free of 65,535** — essentially full. Channels: 0 DF1 point-to-point 19.2K; 1A DH+ 57.6k node 2; 1B Remote I/O scanner 230.4k (racks 12, 13, 14, 15, 20, 2, 3); 2A DH+ 230.4k node 2; 2B inactive. Chassis: local 1771-A1B (4 slots) + remote 1771-A4B (racks 12, 14, 2) and 1771-A2B (rack 20) via 1771-ASB Series B. Last comms in file via Ethernet gateway 192.168.250.50 (TCP-2) — the /60 has no Ethernet port of its own. Full transcription: `docs/04-rsp-open-findings.md`.
- Export done (2026-12-29): `.PC5` Complete Program Save (11 LADDER files 2–12, 3,533 rungs, 10 MSGs), ASCII `.EAS`/`.SY5`/`.SY6`, IOC `.XML` with per-slot modules (1771-IBN ×16, 1771-OBD ×16, 1771-IFE ×5, 1771-IFE/C ×2, 1771-OFE2/B ×2, 1771-IR/B ×2, 1771-IAD ×1). Parsed to `artifacts/llm-export/2026-12-29/parsed/` via `src/llm/pc5_to_markdown.py`; findings in `docs/06-export-findings.md`. MG24 MSG setups still to decode; destinations are in MG24, not on rungs.
- Lab/test PC (not the line PC): RSLinx Classic 2.57.00.14 CPR9 SR3, **nothing configured**; RSLogix 5 7.10.00 CPR7 (corroborated inside `CONVEYOR.RSP`'s PROCESSOR stream as revision 7.10.00.11). Backup working copy `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP`, hash-identical (`03bd53f3…936d6`) to the Kingston USB original. RSWho driver/node list must be captured on the **factory PC** — the test PC's empty RSLinx proves nothing about it. Open checklist: `docs/03-open-rsp-checklist.md`; depth: skill `references/rslogix5-rsp.md`.
- Running RSLogix 5 on the Linux host (Fedora 45, Wine 11.21 Staging, KVM/QEMU present) is possible offline only, pending installer + licence; live DH+/Ethernet via Wine+RSLinx is unproven — factory PC remains live source of truth.
- Ethernet switch already up/configured and **unmanaged** — no mgmt IP/VLAN; segment by physical port only. Subnet/IP range `UNKNOWN`.
- Owner: user (aeize). First downtime window: in one week from 2026-12-29 (≈2027-01-05, exact TBD). Rollback authority: factory manager.
- Baseline + evidence checklist: `/home/aeize/Projects/dh-plus-to-eth-plc/docs/01-baseline-inventory.md`; detailed read-only procedure: `docs/02-data-collection-steps.md`.

## Pitfalls & Gotchas
- Ask data one phase at a time (factory/lab PC → PLC identity → DH+ trunk → ladder/MSG on a backup copy → HMI → Ethernet); later phases depend on IDs from earlier ones, and opening the original USB backup risks overwriting the only copy.
- Do not file `2.57.00.14 CPR9 SR3` as the RSLogix 5 version — that string is RSLinx Classic; get RSLogix 5's version from its own About screen.
