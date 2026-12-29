# TODO — Migration from DH+ to Ethernet PLC

Simple local tracker. Mirror major milestones to GitHub Issues or OpenProject if shared tracking is needed.

## Now (Active)
- [x] 2026-12-29 — Define mission: `docs/00-MISSION.md` (roast, gates G1–G7, deliverables, inventory template)
- [x] 2026-12-29 — Answer gates G1–G7 (pilot-scoped, `STATED`): Conveyor first; MSG + HMI only; no DH+ needed by PLC itself; RSLinx/backups on factory PC; unmanaged switch up; owner/rollback/window — see `docs/01-baseline-inventory.md`
- [ ] Fill `docs/01-baseline-inventory.md` rows to `VERIFIED` following `docs/02-data-collection-steps.md` (Phase 1 factory PC first, then PLC/DH+/ladder/HMI/Ethernet)
- [x] 2026-12-29 — Exported from working copy (offline): .PC5 Complete Program Save, ASCII (EAS/SY5/SY6), IOC (.XML) into `artifacts/llm-export/2026-12-29/raw/` — validated in `docs/06-export-findings.md`
- [x] 2026-12-29 — Parsed with `src/llm/pc5_to_markdown.py` (11 files, 3,533 rungs, 10 MSGs, UNRESOLVED empty) into `artifacts/llm-export/2026-12-29/parsed/`
- [x] 2026-12-29 — Opened `CONVEYOR.RSP` offline on test PC; Controller Properties/channels/I/O transcribed to `docs/04-rsp-open-findings.md` (PLC5/60 Ser A Rev F, 1A 57.6k / 1B scanner / 2A 230.4k, 39 words free)
- [x] 2026-12-29 — Decoded all 10 MSGs from `DATA` control blocks (`src/llm/msg_decode.py` → `docs/07-msg-map.md`); both Setup Screens (MG24:1, N12:220) confirm the decode
- [x] 2026-12-29 — Functional Design Specification `docs/08-functional-design-spec.md` (FR-1…FR-12, MR-1…MR-5)
- [x] 2026-12-29 — 5/80E change list `docs/09-migration-changes.md` (MG even pairs, port 2, integer→MG, peer/IP dependencies)
- [x] 2026-12-29 — System behaviour report `docs/10-system-behaviour-report.md` + Hebrew `docs/10-system-behaviour-report-he.md`
- [x] 2026-12-29 — MSG #1 dive: File 6 Rung 146 N12:220 (Typed Read, 1 word, N12:230 ← B3:18, station 7, 1A; N12:230/4 "4.11.5 IN CHARGE" inhibits 4.14 outputs)
- [ ] Continue MSG dive #2–#10 in `docs/07` order; note EN-gate remap bit 15 → MG word 0 bit 7 on conversion
- [ ] Physical/live confirmation: PLC plate, racks 12/14/20/2, SW1 station/baud 1A+2A, factory-PC RSWho, HMI vendor/model/comms, station 7 type, station 011 identity, reserve IP per 5/80E
- [ ] Link related systems in Obsidian Brain (`/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`)

## Next (in order — see mission doc §7 phases)
- [ ] Data + MSG map (`docs/02-data-and-msg-map.md`): one row per MSG, IP plan, data-table cross-reference
- [ ] Ladder baseline (`docs/03-ladder-baseline.md`): proven .RSS per PLC, rung inventory, change log
- [ ] Schemes (`docs/04-schemes/`): current DH+ trunk, target Ethernet, per-chassis channel map, cutover sequence
- [ ] Migration design (`docs/05-migration-design.md`): per-PLC swap/bridge/retain decision table
- [ ] Pilot cutover (Conveyor candidate) with rollback drill, then roll out one dependent line at a time
- [ ] Verification & acceptance (`docs/06-verification.md`): signed row per PLC, then close DH+

## Backlog / Ideas
- [ ] Consider a dedicated `roast-me` skill (pressure-test mission/assumptions before design) — none installed yet

## Done
- [x] 2026-12-29 — Scaffolded project workspace
