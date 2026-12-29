# 00 — Mission: DH+ to Ethernet (Poly / PLC-5)

> Status: DRAFT — mission stated, not yet approved. No design, IP plan, or cutover
> is approved until Decision Gates G1–G7 in §6 are answered with evidence.
> Last updated: 2026-12-29

## 1. The roast (read this first)

You did not buy a migration. You bought processors.

- A PLC-5/80E (1785-L80E) adds **one Ethernet channel** and keeps
  DH+/Remote I/O. DH+ does not disappear because a new CPU has an Ethernet port.
  Until you say what is supposed to stop using DH+ — programming, MSG between
  PLCs, HMI/SCADA, remote I/O — "move the data to eth" is a slogan, not a scope.
- PLC-5/E processors are messaging devices on Ethernet (DF1 over EtherNet/IP),
  not EtherNet/IP I/O producers/consumers. If the plan silently assumes
  produced/consumed tags, a scanner, or a modern I/O update rate, it will break
  on first test. Decide: Ethernet for **MSG/programming only**, or is there a
  gateway/scanner in front of it?
- "Poly system" is currently doing all the work in this sentence and explaining
  none of it. How many PLC-5s? Which models/firmware? Which lines, racks,
  HMIs, and people depend on each one? One uninventoried DH+ trunk can hold
  64 nodes; migrating "the Poly system" as one unit is how a 2-hour job
  becomes a weekend with the line down.
- There is no baseline yet: no .RSS backup proven to restore, no ladder
  inventory, no MSG map, no data-table cross-reference, no DH+ station/baud
  table. Migrating ladder you have not read is copying faults forward at
  higher speed.
- A 5/80E swap is not a 1:1 swap until memory, I/O chassis count, channel
  configuration, and remote I/O addressing are proven compatible for *each*
  existing CPU being replaced. 100K words / 3072+3072 points is a ceiling,
  not a guarantee for your program.
- No owner, no downtime window, no rollback trigger, no acceptance test is
  named. Without those, "done" means "the Ethernet light is green".

Rule that follows from all of the above: **no IP is assigned, no ladder is
edited, and no CPU is swapped until its baseline row is verified and its
rollback is written.** The 5/80E is the destination hardware; the project
is the evidence that gets it there safely.

## 2. Mission statement (draft — approve or rewrite, do not silently edit)

> Migrate the Poly system's PLC-5 communication from Data Highway Plus (DH+)
> to Ethernet using the purchased PLC-5/80E processors, one PLC/line at a
> time, without losing ladder, data-table, or remote-I/O behaviour that the
> line depends on — and leave behind an inventory, MSG/data map, ladder
> baseline, and network scheme that prove what changed and how to roll back.

Scope is deliberately gated. If "Poly system" includes PLCs that only need
programming access, or remote I/O that must stay on DH+, say so in §4 and
shrink the mission instead of discovering it at cutover.

## 3. Facts — separated by confidence

### 3.1 Stated by the user (2026-12-29, unverified on site)
- Factory "poly system" currently runs PLC-5 processors.
- Current protocol: DH+.
- New PLC-5/80E processors have been purchased to move data to Ethernet.
- Conveyor is the first / pilot sub-project of this migration
  (`subprojects/conveyor/`).
- What moves: PLC-to-PLC MSG + HMI data. No DH+ node is expected to need
  to keep working for the conveyor PLC itself; field connections stay.
- RSLinx is on the factory PC, with live running PLC data and backups.
- Ethernet switch is already up/configured and unmanaged.
- Owner: the user. First downtime window: in one week from 2026-12-29
  (≈2027-01-05, exact TBD). Factory manager can call rollback.
- Full gate-answer table: `docs/01-baseline-inventory.md`.

### 3.2 Verified externally (Rockwell Automation publications)
- PLC-5/80E / 1785-L80E: 100K words user memory, up to 3072 inputs +
  3072 outputs (16/32-pt modules), 1 Ethernet channel + 2 DH+/Remote I/O
  channels, 1 serial port. Source: 1785-QR001, 1785-IN063B, 1785-UM012.
- Ethernet PLC-5: Ethernet channel (Ch. 2, RJ45), DH+ channel 1A
  default, switch assembly SW1 sets DH+ station number and baud
  (57.6 / 230.4 kbps); Ethernet configuration jumper (802.3 / ENET%)
  and hardware Ethernet address label on the processor.
- PLC-5/E Ethernet is messaging-oriented; it does not provide
  EtherNet/IP production I/O connections. Verify against your actual
  RSLinx / HMI stack before assuming otherwise.

### 3.3 Assumed — treat as false until checked
- All current CPUs are models that fit on a 5/80E chassis/memory envelope.
- Current ladder runs in RSLogix 5 with a version that will open the
  existing .RSS files on the workstation that will do the migration.
- Every DH+ node is a PLC-5 (not a 1771-ASB, panel, printer, or gateway).
- The plant Ethernet network can absorb PLC-5 traffic, and an IP/subnet,
  switch, and transceiver/10BASE-T path are available per CPU.
- "Data to Ethernet" means MSG traffic, not a change to I/O wiring.

## 4. Scope (draft — gated on §6)

### In scope (once gates pass)
- Per-PLC baseline: hardware, firmware, ladder, data tables, DH+ config.
- Per-PLC migration decision: 1:1 CPU swap to 5/80E, DH+ retained as
  bridge, or DH+ removed for that node — recorded per PLC, not globally.
- Ethernet configuration: IP plan, channel config, MSG re-pointing from
  DH+ station to Ethernet node, RSLinx/HMI path.
- Ladder changes only where needed for comms (MSG, channel faults, timers);
  control logic preserved unless a fault is documented and approved.
- Cutover per line, verification, rollback to the previous CPU/program.

### Out of scope (until explicitly added)
- Replacing PLC-5 control logic with a modern controller (ControlLogix etc.).
- Rewiring field I/O, motors, or sensors for the sake of the migration.
- Changing the Poly process recipes/setpoints.
- Any HMI/SCADA rewrite beyond the comms path (driver, node, MSG target).
- Removing DH+ trunk/termination before every dependent node is proven
  on Ethernet.

### Non-goals
- "Faster" as a goal. If scan, update rate, or MSG latency is not measured
  before and after, do not claim an improvement.

## 5. What this project needs (deliverables)

Organize by evidence type. Nothing in §5.2–5.6 is real until §5.1 exists.

### 5.1 Baseline inventory — `docs/01-baseline-inventory.md` (template: §8)
- Every PLC-5: location/line, catalog no., firmware, chassis, I/O modules,
  serial/DH+ switch settings, battery, program name/version.
- Every DH+ node: station no., baud, device type, trunk segment, terminator.
- Every Ethernet consumer today: workstation, RSLinx, HMI/SCADA, terminal.
- The Poly system boundary: lines, panels, people, shifts, downtime windows.
- Software baseline: RSLogix 5 version, RSLinx version, OS, workstation(s),
  .RSS backup location + restore test date.

### 5.2 Data — `docs/02-data-and-msg-map.md`
- Data-table inventory per PLC: file type, size, free space on target.
- Cross-reference: every B3/N7/F8/S2 etc. block touched by comms logic.
- MSG map: source, destination (DH+ station / future IP), rung, data type,
  length, error handling, expected rate. One row per MSG instruction.
- Produced/consumed or shared data that crosses CPUs — owner, writer, reader.
- IP plan: subnet, gateway, reserved ranges, one row per Ethernet device.

### 5.3 Ladder logic — `docs/03-ladder-baseline.md` + `src/ladder/`
- Proven .RSS backup per PLC (path, hash, date, restore-tested — see RUNBOOK).
- Rung inventory: comms/MSG routines, channel-fault logic, timers/counters
  feeding comms, forced I/O, program-mode switches.
- Change log per rung: before / after / reason / who approved / tested how.
- No silent edits: control-logic changes need a separate approval from
  comms-only changes.

### 5.4 Schemes / diagrams — `docs/04-schemes/`
- Current DH+ trunk scheme: nodes, stations, baud, trunk length, terminators.
- Target Ethernet scheme: switch, segment, IP plan, DF1 over EtherNet/IP path.
- Per-chassis scheme: rack, slots, modules, channel 1A/1B/2 mapping.
- Cutover scheme per line: sequence, who stops/starts what, stop criteria.
- Diagram rule: a scheme not drawn from a verified inventory row is marked
  `UNVERIFIED` on the diagram itself.

### 5.5 Migration design & cutover — `docs/05-migration-design.md`, RUNBOOK
- Per-PLC decision table: swap / bridge / retain DH+ (with reason).
- Sequencing: pilot line first (Conveyor is the candidate — prove it, don't
  assume it), then one line at a time, never two dependent PLCs at once.
- Cutover checklist + rollback trigger per PLC (see RUNBOOK §5, to fill).
- Training / handover note for the operator who owns the next fault.

### 5.6 Verification & acceptance — `docs/06-verification.md`
- Before/after per PLC: scan time, MSG success/failure counters, I/O point
  read-back, HMI read/write, DH+ link status if retained.
- Acceptance is a signed row per PLC, not "seemed fine on the day".
- Known-differences list: anything that intentionally changed (baud, station,
  IP, MSG path) and why.

## 6. Decision gates — answer before design

| Gate | Question | Blocks | Evidence needed |
| --- | --- | --- | --- |
| G1 | What is the Poly system, exactly? Lines, PLCs, HMIs, users? | Everything | Inventory §5.1, line list |
| G2 | How many PLC-5s, which catalog numbers & firmware? | CPU fit, memory | Plate/photo + 1785-UM012 check |
| G3 | What must move to Ethernet: programming, MSG, HMI, or I/O? | Whole architecture | MSG map §5.2 + HMI driver |
| G4 | Does anything stay on DH+ (remote I/O, ASB, panel)? | "Remove DH+" claim | DH+ trunk scheme §5.4 |
| G5 | RSLogix 5 / RSLinx versions, workstation, .RSS backup proven? | Any ladder work | Restore test, RUNBOOK §4 |
| G6 | Ethernet: subnet, switch, IP range, 10BASE-T path per CPU? | IP assignment | Network owner + switch scheme |
| G7 | Pilot line, downtime window, owner, rollback trigger? | First cutover | Signed pilot plan |

If a gate is answered from memory, write `ASSUMED` next to it — and re-open
it when someone checks on site.

### Gate status after first answers (2026-12-29)
G3, G4, G5 (partial), G6 (partial), G7 answered as `STATED` in
`docs/01-baseline-inventory.md`; G1/G2 still `UNKNOWN` beyond "Conveyor is
first". Pilot-scoped: the plant-wide Poly count is deferred until the
Conveyor pilot proves the pattern. No gate is `VERIFIED` yet — verification
is the factory-PC / on-site evidence list in baseline inventory §6.

## 7. Phases (only after §6 gates)

1. **Inventory** (§5.1) — no changes to any live CPU.
2. **Map** (§5.2–5.4) — data, MSG, ladder baseline, current + target schemes.
3. **Pilot** — one PLC/line (Conveyor candidate), full cutover + rollback drill.
4. **Roll out** — one dependent line at a time; review after each.
5. **Close DH+** — only when §5.6 acceptance is signed for every dependent node.
6. **Hand over** — updated RUNBOOK/HANDOFF/DECISIONS, operator note, archive.

## 8. Inventory template (fill one row per device; see §5.1)

Copy into `docs/01-baseline-inventory.md`. Mark every cell `VERIFIED` only
with a source: plate photo, RSLogix screen, physical check, or document name.

### 8.1 PLC inventory
| ID | Line / location | Catalog no. | Firmware | Chassis / slots | Channels 1A/1B/2 | DH+ station / baud | Program (.RSS, version, hash) | Battery | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PLC-01 |  |  |  |  |  |  |  |  | UNKNOWN |

### 8.2 DH+ node inventory
| Node | Device type | Station | Baud | Trunk segment | Terminator | Depends on (PLC/HMI) | Target after migration | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  | UNKNOWN |

### 8.3 Software / comms inventory
| Item | Version | Location / workstation | Used by | Backup / restore tested | Status |
| --- | --- | --- | --- | --- | --- |
| RSLogix 5 |  |  |  |  | UNKNOWN |
| RSLinx |  |  |  |  | UNKNOWN |
| HMI / SCADA driver |  |  |  |  | UNKNOWN |

### 8.4 Ethernet readiness
| Item | Value | Owner | Status |
| --- | --- | --- | --- |
| Subnet / gateway |  |  | UNKNOWN |
| Switch(es) / ports per CPU |  |  | UNKNOWN |
| IP range reserved for PLC-5/80E |  |  | UNKNOWN |
| 10BASE-T / transceiver path |  |  | UNKNOWN |

## 9. Open questions to the user (answer in any order)

1. G1/G2 — How many PLC-5s are in the Poly system, and which models?
   Conveyor only, or is Conveyor one of several lines?
2. G3 — What is "the data": PLC-to-PLC MSG, HMI/SCADA reads/writes,
   programming access, or all three?
3. G4 — Is any remote I/O (1771-ASB/scanner) or panel still on DH+ that
   must keep working during/after the move?
4. G5 — Do you have RSLogix 5 + RSLinx installed somewhere, and a .RSS
   for each PLC — or is the running program the only copy?
5. G6 — Is there a plant Ethernet switch/subnet you can use, or is the
   network part of this project too?
6. G7 — Who owns the pilot, when is the first downtime window, and who
   can say "stop, roll back" during cutover?

## 10. Sources
- Rockwell Automation, 1785-QR001 (PLC-5 Quick Reference) — 5/80E memory,
  I/O, channels, SW1 DH+ station/baud, Ethernet jumper.
- Rockwell Automation, 1785-UM012D-EN-P (Enhanced and Ethernet PLC-5) —
  DH+ channel support, data-table limits, Ethernet/DF1 messaging.
- Rockwell Automation, 1785-IN063B-EN-P (Ethernet PLC-5 Installation) —
  1785-L80E, channel 2 Ethernet, channel 1A DH+ default.