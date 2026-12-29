# HANDOFF — Migration from DH+ to Ethernet PLC

> Authoritative current state of `dh-plus-to-eth-plc`. Keep this concise, factual, and up to date.
> **Last Updated:** 2026-12-29

## 1. Objective & Scope
- **Summary:** Migrate the factory Poly system's PLC-5 communications from Data Highway Plus (DH+) to Ethernet using purchased PLC-5/80E (1785-L80E) processors, one PLC/line at a time. Full draft mission, roast, and decision gates: `docs/00-MISSION.md` (§1–§7).
- **Done Looks Like:**
  - [ ] Every Poly PLC inventoried (§5.1 of mission doc), with DH+ and Ethernet schemes drawn from verified rows
  - [ ] Data + MSG map and ladder baseline proven (`.RSS` backup restore-tested) per PLC
  - [ ] Pilot line cut over to Ethernet on a 5/80E with a drilled rollback; acceptance signed per PLC
  - [ ] DH+ trunk removed only after every dependent node is proven on Ethernet

## 2. Current Verified State
- **Status:** Paper baseline complete 2026-12-29: `.RSP` opened offline (`docs/04`), export set parsed (3,533 rungs / 10 MSGs, `docs/06`), all 10 MSGs decoded (`docs/07`), FDS (`docs/08`), 5/80E change list (`docs/09`), behaviour report EN + HE (`docs/10`, `docs/10-…-he`). Physical/live evidence still open; first downtime window ≈2027-01-05 (exact TBD). Only commits `f07bd7c`…`1c16b14` are on GitHub `main`; docs 00–07, parsers, and handoff edits are still local/untracked — commit before handoff to a fresh instance.
- **Confirmed Working:**
  - Workspace scaffolded at `/home/aeize/Projects/dh-plus-to-eth-plc`.
  - `docs/00-MISSION.md` created: roast, known/assumed/unknown, deliverables taxonomy (data, ladder, schemes), phases, gates G1–G7, inventory templates.
  - Pilot answers recorded: Conveyor first; PLC-to-PLC MSG + HMI only; conveyor PLC needs no DH+ connections (field connections stay); RSLinx + live data + backups on factory PC; switch up/configured, unmanaged; owner = user, factory manager calls rollback.
- **Verified externally (Rockwell 1785-QR001 / 1785-UM012 / 1785-IN063B):**
  - 5/80E = 1785-L80E, 100K words, up to 3072 in + 3072 out, 1 Ethernet channel + 2 DH+/Remote I/O channels. Ethernet is messaging-oriented (DF1 over EtherNet/IP), not EtherNet/IP production I/O.
- **Not Yet Verified / In Progress:**
  - G1/G2 beyond "Conveyor first" (plant-wide PLC count/models, conveyor catalog/firmware), RSLogix 5 version, .RSS paths + restore test, DH+ station/baud + node list, MSG/HMI list, subnet/IP range — evidence list in `docs/01-baseline-inventory.md` §6.

## 3. Immediate Next Steps (In Order)
1. MSG pivot done on paper: `MG24:1` → `MG24:0` (even pair 0/1, port 2, Typed Read 9, `N10:401` ← `N11:301`, T4:191/DN unchanged) and full proposed re-allocation of all 10 MSGs into MG24 pairs 0–19 — `docs/11-rslinx-configuration.md` §1–§2. RSLinx design also in `docs/11`: new `AB_ETHIP-1` EtherNet/IP driver for 5/80E Ch. 2, DH+ driver retained until last MSG moves. Next: bench-verify `MG24:0` (needs COMTEA peer IP), then continue the MSG dive from #2 `N12:231` (`N12:240` ← `N7:0`) in `docs/07-msg-map.md` order. Conversion rule for all: MG even pairs, port 2, EN gate remaps bit 15 → MG word 0 bit 7.
2. Physical/live confirmation (Phases 2–3, 5–6 of `docs/02`): PLC plate, racks 12/14/20/2, SW1 station/baud on 1A/2A, factory-PC RSWho list, HMI vendor/model/comms path, station 7 type, station 011 identity, reserve one IP per 5/80E.
3. Resolve File 12 DRY_PID call mechanism (no `JSR 12` in export) and File 10 dryer sequence (Hebrew comments garbled in export).
4. Confirm exact downtime date/time and write rollback stop criteria in `subprojects/conveyor/RUNBOOK.md` before the window; bench-download the converted project to a 5/80E first.

## 4. Blockers & Open Questions
- Conveyor PLC catalog/firmware, DH+ station/baud, and MSG/HMI list are still `UNKNOWN` — no cutover design until baseline inventory rows are `VERIFIED`. A single unlisted DH+ dependent (ASB/remote chassis) would reopen G4.
- Exact first downtime date/time (≈2027-01-05) and rollback stop criteria unconfirmed.

## 5. Key Files & Artifacts
| Path | Role |
| --- | --- |
| `AGENTS.md` | Agent instructions & hard guardrails |
| `RUNBOOK.md` | Setup, operation, verification, rollback |
| `DECISIONS.md` | Decision log |
| `hermes/skill/SKILL.md` | Reusable Hermes skill knowledge |
| `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md` | Obsidian Brain hub note |

## 6. Recent Session Log
- **2026-12-29:** MSG pivot recorded on paper: `MG24:1` → `MG24:0` (even pair 0/1, port 2) as template; all 10 MSGs re-allocated into MG24 pairs 0–19 (PROPOSED, MSG-map order), plus RSLinx design — new `AB_ETHIP-1` EtherNet/IP driver for 5/80E Ch. 2, DH+ driver retained until last MSG moves — in `docs/11-rslinx-configuration.md`. No factory-PC changes yet; subnet/IP, peer IPs, and existing driver names still `UNKNOWN`.
- **2026-12-29:** Initialized project from `nilit-workflow-template`.
- **2026-12-29:** Mission defined in `docs/00-MISSION.md` (user: PLC-5/DH+ Poly system → purchased 5/80E to Ethernet). No `roast-me` skill exists in the installed set; applied roast-me style manually. Key correction recorded: 5/80E adds Ethernet, retains DH+ — DH+ removal is per-node decision, not automatic.
- **2026-12-29:** Pilot answers recorded (all `STATED`, unverified): Conveyor first; PLC-to-PLC MSG + HMI only; conveyor PLC needs no DH+ connections, field connections stay; RSLinx + live data + backups on factory PC; switch up/configured, unmanaged; owner = user, first window in one week (≈2027-01-05, exact TBD), factory manager calls rollback. Baseline instantiated in `docs/01-baseline-inventory.md`.
- **2026-12-29:** `.RSP` opened offline on test PC (RSLogix 5 Pro 7.10.00 CPR7): PLC5/60 Series A Rev F, 65,496/39 words free, channels 0 DF1 / 1A DH+ 57.6k node 2 / 1B scanner 230.4k racks 12,14,20,2 / 2A DH+ 230.4k / 2B inactive — `docs/04-rsp-open-findings.md`. Export set (`.PC5/.EAS/.SY5/.SY6/.XML/…`) parsed by `src/llm/pc5_to_markdown.py`: 11 files, 3,533 rungs, 10 MSGs — `docs/06`. All 10 MSGs decoded from `DATA` control blocks (`src/llm/msg_decode.py`, `docs/07`): 9 on 1A, 1 on 2A; partners COMTEA 027, Poly 05, stations 011 and 7. FDS `docs/08`, 5/80E change list `docs/09`, behaviour report `docs/10` + Hebrew `docs/10-…-he`. MSG #1 dive done (File 6 Rung 146). GitHub repo `azetay27-ship-it/dh-plus-to-eth-plc` created from enoch's `gh`; commits `f07bd7c`, `a01c8f6`, `10c06d6`, `1c16b14` on `main`. `artifacts/` is gitignored — regenerate parsed chunks with the parser; raw export copies live in `artifacts/llm-export/2026-12-29/raw/` and `/home/aeize/Documents/NILIT/DH Migrate/`.
