# 01 — Baseline Inventory (Pilot: Conveyor)

> Instantiated from `docs/00-MISSION.md` §8. Status values:
> `STATED` = user said it 2026-12-29, not yet checked on site;
> `VERIFIED` = checked with a source (plate photo, RSLinx/RSLogix screen,
> physical check, document name — record it in the row);
> `UNKNOWN` = no data yet. Do not design cutover from `STATED` alone.
> Last updated: 2026-12-29

## Pilot decision

Conveyor is the **first / pilot** line. Parent Poly system beyond Conveyor
is still `UNKNOWN` — this inventory proves the pilot pattern, it does not
describe the whole plant.

## Gate answers recorded 2026-12-29 (see `docs/00-MISSION.md` §6)

| Gate | Answer | Status | Still needed before cutover |
| --- | --- | --- | --- |
| G1 Poly system / boundary | Conveyor is first. Total PLC/line count `UNKNOWN` — user has no data right now. | STATED | Conveyor PLC IDs only; plant-wide count deferred until pilot |
| G2 PLC models / firmware | Conveyor file is PLC5/60, Series A, Revision F (FILE, `docs/04-rsp-open-findings.md`); plant-wide count still `UNKNOWN`. | FILE | Physical plate + live firmware for CV-PLC-01; other Poly PLCs (deferred) |
| G3 What moves to Ethernet | PLC-to-PLC MSG + HMI data. File shows ≥8 MSGs (Files 6, 8, 9, 10) — destinations/types still need Setup Screens. Last session already used Ethernet via 192.168.250.50 gateway. | STATED + FILE (partial) | MSG Setup Screens (one per MSG) + HMI driver/node |
| G4 DH+ dependents | File: DH+ on 1A (57.6k, node 2) **and** 2A (230.4k, node 2), Link 0; 1B scanner serves racks 12, 14, 20, 2 via 1771-ASB Series B. "No DH+ needed by PLC itself" is a target, not a file fact — what 2A's DH+ serves is unknown. | FILE (revised) | MSG Setup Screens + physical SW1/trunk walk; confirm racks 12/14/20/2 |
| G5 Software / backups | Lab/test PC: RSLinx Classic 2.57.00.14 CPR9 SR3, **nothing configured**; RSLogix 5 7.10.00 CPR7 (user-stated). Backup working copy `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP`, hash-identical to Kingston USB original. | STATED + file VERIFIED | Factory-PC RSLinx version + driver/node list (live config is there, not on test PC); open/restore-test the working copy |
| G6 Ethernet | Switch already up and configured, **unmanaged** (no management IP/VLAN control). Subnet/IP range `UNKNOWN`. | STATED | Subnet/gateway from factory PC/HMI, IP reserved for each 5/80E |
| G7 Pilot / window / owner | Owner: user (aeize). First downtime window: in one week from 2026-12-29 (≈2027-01-05, exact date/time TBD). Rollback authority: factory manager. | STATED | Exact window + rollback trigger (who/what decides "stop") |

## 1. PLC inventory — Conveyor pilot

| ID | Line / location | Catalog no. | Firmware | Chassis / slots | Channels 1A/1B/2 | DH+ station / baud | Program (.RSS, version, hash) | Battery | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CV-PLC-01 | Conveyor (physical location TBD) | **PLC5/60, Series A, Revision F** (FILE) | FILE (Rev F in file; live firmware pending) | Local 1771-A1B (4 slots); remote 1771-A4B×3 + 1771-A2B×1 via 1771-ASB Series B (FILE) | 0: DF1 PtP 19.2K; 1A: DH+ 57.6k node 2; 1B: R/O scanner 230.4k (racks 12,13,14,15,20,2,3); 2A: DH+ 230.4k node 2; 2B: Inactive (FILE) | 1A node 2 / 57.6k; 2A node 2 / 230.4k, Link 0 (FILE) | `CONVEYOR.RSP` — program CONVEYOR, 13 files / 54785 words, data 56 files / 10297, **39 words free**; hash `03bd53f3…936d6` | UNKNOWN | FILE (open 2026-12-29) |

Full transcription: `docs/04-rsp-open-findings.md`. Last comms in file via Ethernet gateway 192.168.250.50 (TCP-2) — the /60 itself has no Ethernet port.

Phase 1 evidence (2026-12-29, user + on-disk check):
- Host is a **lab/test PC, not the line PC** — RSLogix 5 is present here;
  all PCs use the same user (hostname/OS not recorded, user said not needed).
- RSLinx Classic **2.57.00.14 CPR9 SR3** (user-stated; matches NVD
  `cpe:2.3:a:rockwellautomation:rslinx:2.57.00.14:cpr9_sr3:classic`).
  Driver/node list not yet captured — still needed from this PC.
- Backup source: USB `KINGSTON`, single conveyor file found:
  `/run/media/aeize/KINGSTON/CONVEYOR.RSP` — 3,302,352 bytes,
  modified 2026-12-16 08:44 +0200, sha256
  `03bd53f3a43d338749961a847d370171ea9fcd97fae78e688b37e15757e936d6`.
  File header: RSLogix 5 project, name `CONVEYOR`, created 2001-08-14,
  last saved 2026-09-12 09:34:44. (`.RSP` = RSLogix 5/PLC-5 source project;
  `.RSS` is RSLogix 500/SLC — do not confuse them.)
- RSLogix 5 version: **7.10.00 CPR7** (user-stated, 2026-12-29). Corroborated
  inside the file itself: `PROCESSOR` stream reads
  "RSI RSLogix 5 revison 7.10.00.11" — so this is RSLogix 5, not RSLogix 500.
  Open/restore test still pending.
- This machine (Fedora 45, x86_64) has Wine 11.21 Staging installed but no
  RSLogix/RSLinx in the Wine prefix and no installer found on disk — running
  RSLogix 5 here would need the installer + licence; KVM/QEMU are present
  for a Windows VM alternative. Offline `.RSP` viewing under Wine is
  plausible (32-bit Win2000/XP-era app); live DH+/Ethernet via Wine+RSLinx
  drivers is unproven — factory PC remains the live source of truth.
- Working copy verified identical to USB original:
  `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP` — same size,
  modified time, and sha256 `03bd53f3…936d6`. USB was unmounted at
  re-check time, so the local copy is the current working source.
- Test PC has **nothing configured** in RSLinx — the live driver/node
  list must be taken on the factory PC (see G5).

## 2. DH+ node inventory — Conveyor pilot

| Node | Device type | Station | Baud | Trunk segment | Terminator | Depends on | Target after migration | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CV-DH-01 | Conveyor PLC (current CPU) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | Conveyor HMI / other PLCs via MSG | Ethernet (5/80E, Ch.2); DH+ not needed by PLC itself | STATED (target) / UNKNOWN (current) |

Per user answer: field connections stay; no DH+ node is expected to remain
for the conveyor PLC itself. Verify before cutover — a single ASB/remote
chassis would change this row's target to "bridge via 5/80E Ch.1A/1B".

Fill one row per conveyor PLC found. A row is `VERIFIED` only with a source
named in the row (e.g. "plate photo 2026-12-30", "RSLinx screen").

## 3. Software / comms inventory

| Item | Version | Location / workstation | Used by | Backup / restore tested | Status |
| --- | --- | --- | --- | --- | --- |
| RSLinx Classic | 2.57.00.14 CPR9 SR3 (lab PC) | Lab/test PC: **nothing configured**; live config is on factory PC | Live PLC data via RSWho (factory PC) — driver/node list pending there | Driver list pending (factory PC) | STATED |
| RSLogix 5 | 7.10.00 CPR7 (confirmed by file revision 7.10.00.11) | Lab/test PC | Ladder open/edit on backup copy | Opened 2026-12-29 (screenshots in `docs/04-rsp-open-findings.md`); opened cleanly per screenshots — save-over not yet re-hashed | STATED / FILE-opened |
| HMI / SCADA driver | UNKNOWN | UNKNOWN | Conveyor HMI data | UNKNOWN | UNKNOWN |
| PLC program backups | `CONVEYOR.RSP` (RSLogix 5) | Working copy: `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP`; source USB `KINGSTON` (now unmounted) | Conveyor PLC (1 file found) | sha256 `03bd53f3…936d6`, 3,302,352 B, last saved 2026-09-12; copy hash-identical; opened in 7.10.00 — re-hash after close to prove no save-over | VERIFIED (file + open) |

## 4. Ethernet readiness — Conveyor pilot

| Item | Value | Owner | Status |
| --- | --- | --- | --- |
| Switch | Already up and configured; unmanaged — no mgmt IP, no VLANs | Factory (confirm) | STATED |
| Subnet / gateway | UNKNOWN | UNKNOWN | UNKNOWN |
| IP range reserved for PLC-5/80E | UNKNOWN | aeize | UNKNOWN |
| 10BASE-T / transceiver path to 5/80E | UNKNOWN (5/80E Ch.2 RJ45) | aeize | UNKNOWN |
| HMI / RSLinx Ethernet path | UNKNOWN | aeize | UNKNOWN |

Unmanaged switch consequence: segment by physical cable/port only — no
VLAN, port security, or remote switch config. Record which switch/port
each conveyor device uses in the cutover scheme.

## 5. Pilot cutover constraints (from G7)

- Owner: aeize. Rollback decision: factory manager.
- First downtime window: in one week from 2026-12-29 (≈2027-01-05).
  Exact date/time `UNKNOWN` — do not schedule ladder/MSG work against a
  guessed window.
- Rollback = return conveyor PLC to previous CPU + previous program
  (path/hash to be filled in §1/§3 before the window). Drill it once
  before the real window if the line allows.
- Stop criteria: to be written in `subprojects/conveyor/RUNBOOK.md`
  before the window (e.g. HMI no read/write, MSG errors, I/O mismatch).

## 6. Next evidence to collect (in order)

Detailed read-only procedure, exact fields, and evidence naming:
`docs/02-data-collection-steps.md` (Phases 1–7). In short:

1. Factory PC: RSLinx version, RSLogix 5 version, backup folder path,
   list conveyor .RSS files; restore-test one.
2. Conveyor PLC(s): catalog no., firmware, chassis/slots, DH+ station/baud
   (SW1), program name/version.
3. DH+ trunk for conveyor: every node, station, terminator — prove G4.
4. MSG + HMI list: every PLC-to-PLC MSG and HMI read/write for conveyor.
5. Ethernet: subnet/gateway, switch ports, one free IP per 5/80E.