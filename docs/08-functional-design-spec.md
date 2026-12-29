# 08 — Functional Design Specification: CONVEYOR (PLC-5/60)

> Status: `FILE`-based draft, 2026-12-29. Every fact below is
> traced to the offline export set (`CONVEYOR.PC5` + `.EAS` +
> `.XML`, sha256 in `docs/06-export-findings.md`) or to the
> RSLogix 5 open recorded in `docs/04-rsp-open-findings.md`.
> Where the export does not prove a behaviour, the field is
> marked `UNKNOWN` — do not treat this document as a
> commissioning record. Physical / live confirmation is
> pending (see §10).
> Supersedes nothing; feeds `docs/05-migration-design.md`
> (to be written) for the 5/80E cutover.

## 1. Purpose

This specification defines, in one place, what the conveyor
PLC does, what it talks to, and what the DH+ → Ethernet
migration must preserve. It is the baseline against which
the 5/80E program is checked after cutover: any behaviour
not listed here is either undocumented in the export or
`UNKNOWN`, and must be found before the first downtime
window (≈2027-01-05).

## 2. Scope

- In scope: the single PLC-5/60 named `CONVEYOR`, its
  11 ladder files, its 35 exported data files, its 10 MSG
  instructions, and its local + 4 remote I/O racks.
- Out of scope (separate PLCs, not in this program): the
  COMTEA station (027), the Poly station (05), the station
  011 target, and the station 7 device(s). Their internal
  logic is described only by what CONVEYOR reads/writes.
- The HMI/MMI: only the MMI image words and alarm handling
  inside this program are in scope; the MMI hardware
  (vendor, model, firmware, comms path) is `UNKNOWN` —
  no MSG in this program is addressed to an HMI by name
  (see §6.3).

## 3. System overview

The PLC controls material movement for the Poly line:
lots are weighed, routed through the 4.11 conveyor stages
(1–11), transferred to the 4.14 dryer-feed tanks
(4.14.1–4.14.16), dried, skinned, and finished through
VESLA 7/8 units. The program is one dispatcher
(`DESTINAT`) that reads analog weights and then JSRs,
in order, into nine area files (see §5). All field
devices are behind four remote 1771 racks scanned over
channel 1B Remote I/O; all peer data exchange is DH+
MSG. The CPU itself has no Ethernet port — its last
programming session reached it through the Ethernet
gateway at 192.168.250.50.

## 4. Hardware baseline

| Item | Value | Evidence |
| --- | --- | --- |
| Processor | PLC5/60, Series A, Revision F, Enhanced, 65535 words | Controller Properties, `FILE` |
| Memory used / free | 65,496 / **39 words** | Controller Properties, `FILE` |
| Program / data files | 13 program files (54,785 words); 56 data files (10,297 words) | Controller Properties, `FILE` |
| Ch. 0 | DF1 Point-to-Point, 19.2K, node 0, BCC | Channel dialog, `FILE` |
| Ch. 1A | DH+, 57.6k, node 2, Link 0 | Channel dialog, `FILE` |
| Ch. 1B | Remote I/O scanner, 230.4k, racks 12/13, 14/15, 20, 2/3 | Channel dialog, `FILE` |
| Ch. 2A | DH+, 230.4k, node 2, Link 0 | Channel dialog, `FILE` |
| Ch. 2B | Inactive | Channel dialog, `FILE` |
| Local chassis | 1771-A1B (4 slots), rack 0 — all slots empty in export | XML, `FILE` |
| Remote racks | 1771-A4B ×3 (racks 12, 14, 2) + 1771-A2B (rack 20), all via 1771-ASB Series B | XML, `FILE` |
| Modules (44 populated slots) | 1771-IBN ×16, 1771-OBD ×16, 1771-IFE ×5, 1771-IFE/C ×2, 1771-OFE2/B ×2, 1771-IR/B ×2, 1771-IAD ×1 | XML census |
| Target CPU | 1785-L80E (5/80E): 100K words, 1 Ethernet + 2 DH+/RIO channels (1A/1B) | ADR-0002 |
| Software | RSLogix 5 Pro 7.10.00 CPR7 (file rev 7.10.00.11); RSLinx Classic 2.57.00.14 CPR9 SR3 (factory PC) | `FILE` / `STATED` |

The 39-words-free program fits a 100K-word 5/80E with
headroom, but the migration must not add data/logic
casually — the source program was written to the edge
of its CPU.

## 5. Program architecture

### 5.1 Dispatcher

File 2 `DESTINAT` (423 rungs) is the entry point. Its
first rungs read analog inputs (rung descriptions:
"READING THE ANALOG INPUT OF 4.14 WEIGHT",
"READING THE ANALOG INPUT OF WEIGHT VESLA") and, at its
last nine rungs (414–422), JSRs in fixed order:

```
File 2 DESTINAT
  ├─ rung 414 → File 3  LINE
  ├─ rung 415 → File 4  4_11_1_6
  ├─ rung 416 → File 5  4_11_7_11
  ├─ rung 417 → File 6  4_14_4_16
  ├─ rung 418 → File 7  ALARM_MMI
  ├─ rung 419 → File 8  REPORT
  ├─ rung 420 → File 9  SKIN
  ├─ rung 421 → File 10 DRYERS
  └─ rung 422 → File 11 VESLA7_8
```

File 12 `DRY_PID` (66 rungs) is **not JSR'd from any
file** in the export — no `JSR 12` appears anywhere.
Whether it is scanned by another mechanism, retained
for reference, or dead code is `UNKNOWN` and must be
confirmed before the migration drops or keeps it.

### 5.2 Area files (function, from rung descriptions + EAS)

| File | Name | Rungs | Function (evidence-based) |
| --- | --- | --- | --- |
| 3 | LINE | 517 | Conveyor line sequencing: stage advance ("4.11.3 can pass to the next step"), acknowledgements per 4.11 stage (B3:0/1–/15 "acknowlege for 4.11.x"), move/valve coordination. Heaviest contact logic in the program (2,586 XIC). |
| 4 | `4_11_1_6` | 320 | Control for 4.11 stages 1–6: step start/stop, counters (CTU ×8), timers, weight handling. |
| 5 | `4_11_7_11` | 424 | Control for 4.11 stages 7–11: acknowledge / stop-release / release-step rungs, "end of conveyor" (4.11.7 step 5), forced-next-stage flags. |
| 6 | `4_14_4_16` | 477 | Dryer-feed tanks 4.14.1–4.14.16: tank select, discharge ("MSC - tank DISCHARGE", DA-100 conveyor), dryer continuation; holds 3 of the 10 MSGs (rungs 146, 147, 295). |
| 7 | ALARM_MMI | 257 | Alarm generation and MMI presentation: per-valve hand-mode handling (XV4.141.4 …), alarm latching, MMI image words (e.g. B3:105 = MMI_WORD_7). |
| 8 | REPORT | 112 | Reporting: arithmetic/counters over lot data (ADD ×37, COP ×18, MOV ×72), two MSGs (rungs 1, 2). |
| 9 | SKIN | 231 | Skinning section: interlock alarms (pressure in 4.16.2, valve-open-with-pressure, simultaneous-open checks on XV4.162.1/2). Holds the two COMTEA MSGs (rungs 94, 97). |
| 10 | DRYERS | 226 | Dryer operation: three MG24 reads to station 05 (rungs 64, 67, 179). |
| 11 | VESLA7_8 | 480 | VESLA 7/8 finish units: pressure/weight sequences (EQU ×49, N11:1 "VESLA-7 DESTINATION", N11:101 "VESLA-8 DESTINATION"), inlet/outlet pressure and weight setpoints. |
| 12 | DRY_PID | 66 | Dryer temperature PID loops ("TIC DRYER #1", 20 PID instructions) + valve-timing rungs. Call mechanism `UNKNOWN` (§5.1). |

### 5.3 Data files

35 `DATA` sections are exported (O, I, S, B3, T4, C5, R6,
N7, F8, N9–N12, BT13, T14, N15, B16–B18, T19, B20, N21–N23,
MG24, T25, B26, N27, B28, B50, N51–N55). The controller
reports 56 data files; the export omits defined-but-empty
files — confirm against the Data Files list before quoting
56. Symbol coverage via the ASCII export: 1,994 of 3,117
distinct addresses resolve; the rest stay `[NO SYMBOL]`
and must not be papered over by an LLM or a re-write.

Key data areas:
- `B3` (660 words) — discrete flags: stage acknowledgements,
  valve rotate/position requests, MMI image bits, alarms.
- `N7` (601) — shared process data: destinations, alarms,
  station-05 read buffers (N7:420/424/430).
- `N9`–`N12` (1,000 each) — analog/weight and MSG buffers
  (N10:401/451 COMTEA buffers, N11:301/351 remote COMTEA
  buffers, N12:230/240/350/362 MSG destinations).
- `T4` (301 timers), `C5` (30 counters), `R6` (51 sequencers)
  — cycle gating for the cyclic MSGs.
- `MG24` (21 elements × 56 words) — MSG control blocks.
- `F8` (11 floats) — PID / analog scaling setpoints.
- `BT13` (23 elements × 6 words) — block-transfer control
  blocks for the analog modules.

## 6. Communications

### 6.1 Channels and I/O network

- **1A DH+ (57.6k, node 2)** carries 9 of 10 MSGs.
- **2A DH+ (230.4k, node 2)** carries exactly one:
  File 8 Rung 2, `N12:351` (7 words, station 7). This is
  the channel the migration can free first.
- **1B Remote I/O scanner (230.4k)** scans all field
  I/O through the four ASB racks (12, 14, 20, 2) — this
  network is unchanged by the Ethernet migration; the
  5/80E keeps a 1B channel for it.
- **Ch. 0 DF1** (19.2K) is the serial diagnostic port;
  no MSG uses it. **2B** is inactive.
- Field connections stay: the migration moves MSG/HMI
  data only; the IBN/OBD/IFE/OFE/IR/IAD modules and
  their wiring are untouched.

### 6.2 MSG map (all 10, decoded)

| # | File / Rung | Control | Command | Size | Channel | Station | Local ← Remote | Gating |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 / 146 | N12:220 | PLC-5 Typed Read | 1 | 1A | 7 | N12:230 ← B3:18 | XIO N12:220/15 |
| 2 | 6 / 147 | N12:231 | PLC-5 Typed Read | 1 | 1A | 7 | N12:240 ← N7:0 | XIO N12:231/15 |
| 3 | 6 / 295 | MG24:10 | PLC-5 Typed Read | 1 | 1A | 011 | B3:200/4 ← B3:105/0 | XIC T4:295/DN |
| 4 | 8 / 1 | N12:341 | PLC-3 style | 40 | 1A | 7 | N12:350 ← file 34:181 | XIO N12:341/15 |
| 5 | 8 / 2 | N12:351 | PLC-3 style | 7 | 2A | 7 | N12:362 ← file 12:390 | XIO N12:351/15 |
| 6 | 9 / 94 | MG24:1 | PLC-5 Typed Read | 9 | 1A | 027 | N10:401 ← N11:301 | XIC T4:191/DN |
| 7 | 9 / 97 | MG24:2 | PLC-5 Typed Write | 11 | 1A | 027 | N10:451 → N11:351 | XIC T4:192/DN |
| 8 | 10 / 64 | MG24:5 | PLC-5 Typed Read | 4 | 1A | 05 | N7:420 ← N7:654 | AFI + XIC T4:255/DN |
| 9 | 10 / 67 | MG24:4 | PLC-5 Typed Read | 4 | 1A | 05 | N7:430 ← file 13:566 | AFI + XIC T4:256/DN |
| 10 | 10 / 179 | MG24:6 | PLC-5 Typed Read | 4 | 1A | 05 | N7:424 ← N7:205 | XIC T4:150/DN |

All MSGs are **cyclic**: timer-done gated or self-gated
on the control word's /15 bit; they re-fire each cycle
while the rung condition holds. Only one write exists
in the whole program (MG24:2, to COMTEA). Nine reads
mean the conveyor PLC is predominantly a consumer of
remote data; remote stations hold the authoritative
values (lot numbers, weights — e.g. N10:111+ "FROM
POLY").

### 6.3 Peers and MMI (what it talks to)

| Peer | Evidence | Role |
| --- | --- | --- |
| COMTEA (DH+ 027) | MG24:1 read 9 words, MG24:2 write 11 words | Lot/comm-check exchange: local buffers N10:401 ("K=1 FROM COMTEA") and N10:451 ("K=1 TO COMTEA") ↔ remote N11:301/351. |
| Poly station (DH+ 05) | MG24:4/5/6 reads (4 words each) | Dryer data: local N7:420/424/430 ← remote N7:654, N7:205, file 13:566. |
| Station 011 | MG24:10 read, 1 bit-word | MMI-related single-bit exchange: local B3:200/4 ← remote B3:105/0 (remote = MMI_WORD_7). Identity `UNKNOWN`. |
| Station 7 | N12:220/231/341/351 (4 MSGs) | Single-word / 40-word / 7-word reads from B3:18, N7:0, file 34:181, file 12:390. Device type `UNKNOWN` (PLC-3 style for the 40/7-word reads suggests a PLC-3 or PLC-3-compatible node). |
| MMI / HMI | No dedicated MSG; B3 MMI image words, File 7 ALARM_MMI, MG24:10 bit exchange | MMI presentation and alarm acknowledgement are inside this program; the operator interface hardware, vendor, and its comms path (DH+ station? serial?) are `UNKNOWN` and must be captured in Phase 5. |

## 7. Functional requirements

- **FR-1 Dispatcher order.** File 2 must read the 4.14
  and VESLA analog inputs, then JSR into Files 3–11 in
  the order of §5.1 every scan. Migration must preserve
  this order exactly.
- **FR-2 Stage sequencing.** Files 3–5 advance lots
  through 4.11 stages 1–11 only on the acknowledge /
  release conditions encoded in B3 stage bits; a stage
  must not pass until the next step's acknowledge is
  true (see File 3 rung descriptions).
- **FR-3 Routing.** File 2 and the 4.14 file route
  material to tanks 4.14.1–4.14.16, VESLA 7/8, or the
  silo via the 4-way / 3-way movable valves
  (B3 rotate/position bits). Tank select and discharge
  (DA-100) sequencing is in File 6.
- **FR-4 COMTEA exchange.** Every T4:191 cycle, read
  9 words N11:301 → N10:401; every T4:192 cycle, write
  11 words N10:451 → N11:351. Both on station 027.
  The K=1 comm-check words must round-trip before the
  write is trusted (verify in ladder before cutover).
- **FR-5 Poly exchange.** Every T4:255/256/150 cycle,
  read 4 words from station 05 into N7:420 / N7:430 /
  N7:424 respectively. Dryer decisions in File 10 must
  use the freshest read, gated by the MSG .DN bit.
- **FR-6 Station 7 reads.** N12:220/231 poll single
  words; N12:341 polls 40 words from file 34:181;
  N12:351 polls 7 words from file 12:390 over 2A.
  All self-gated on the control word /15 bit.
- **FR-7 MMI / alarms.** File 7 generates and latches
  alarms (pressure, valve-open-under-pressure,
  simultaneous-open), presents them via B3 MMI image
  words, and honours hand-mode overrides for XV valves.
  Alarm acknowledgement is per-stage via B3:0 bits.
- **FR-8 Reporting.** File 8 computes report values
  (ADD/SUB/COP over lot data) and polls station 7
  (N12:341/351) for the report inputs.
- **FR-9 Skinning interlocks.** File 9 must prevent
  opening XV4.162.1 under pressure in 4.16.2, prevent
  simultaneous XV4.162.1/2 open, and sequence
  XV4.182.12 after XV4.162.1 close.
- **FR-10 Dryer PID.** File 12 runs TIC loops for the
  dryers (20 PID instructions) with valve timing
  rungs; setpoints live in F8. Call mechanism must be
  resolved (§5.1) before any PID change.
- **FR-11 I/O scan.** Field I/O is scanned over 1B
  Remote I/O only; no Ethernet I/O is required by the
  current program. The 5/80E must keep 1B configured
  for racks 12, 14, 20, 2 with the same span addresses.
- **FR-12 Memory discipline.** The migrated program
  must fit the 5/80E (100K words) with explicit
  headroom; no new data files or rungs without a
  recorded reason, mirroring the source program's
  39-words-free discipline.

## 8. Modes, faults, and timing

- **Modes:** run logic is unconditional scan order
  (File 2 → JSR chain). Hand/auto distinctions exist
  at valve level (File 7 hand-mode rungs); a global
  mode word is `UNKNOWN`.
- **MSG error handling:** control words expose
  .EN/.ST/.DN/.ER/.CO bits; error codes sit in the
  control word (.ERR) / MG w1. No retry policy beyond
  the cyclic re-fire is proven from the export —
  confirm .CO/.NR settings per MSG before cutover.
- **Timers:** MSG gating timers T4:150/191/192/255/
  256/295 set the poll cadence; their .PRE values are
  in the DATA export (T4 .CTL/.PRE/.ACC) and must be
  preserved verbatim.
- **Fault behaviour:** I/O scanner fault/inhibit/reset
  are 0 in the 1B configuration; DH+ global status
  flags live in files 53/55. No explicit watchdog or
  first-scan reset sequence was identified in the
  first rungs — confirm at cutover rehearsal.

## 9. Migration requirements (to 5/80E / Ethernet)

- **MR-1 Preserve addresses.** Every local buffer
  (N10:401/451, N7:420/424/430, N12:230/240/350/362,
  B3 bits) keeps its address on the 5/80E; the MSG
  rewrite re-points the *remote* side and the channel
  only.
- **MR-2 Channel mapping.** 1A DH+ messages move to
  Ethernet (DF1 over EtherNet/IP, port 2) one MSG at
  a time; 1B scanner is retained; 2A is freed only
  after N12:351 moves. DH+ is removed per node, never
  by assumption (ADR-0002).
- **MR-3 Program transfer.** Re-create the 11 ladder
  files on the 5/80E in the same JSR order; resolve
  File 12's call mechanism first; verify free memory
  against the 100K ceiling and record it.
- **MR-4 Rollback.** The old /60 program (this
  `.RSP`, sha256 `03bd53f3…936d6`) and the old CPU
  stay available until acceptance; the factory manager
  calls rollback (§6, pilot facts).
- **MR-5 Verification.** Acceptance = the 10 MSG
  exchanges round-trip with the same addresses/sizes,
  stage sequencing advances a test lot 4.11 → 4.14 →
  dryer → VESLA, and alarms present on the MMI.

## 10. Open items

1. HMI/MMI hardware, vendor, firmware, comms path
   (Phase 5 of `docs/02-data-collection-steps.md`).
2. Station 7 device type; station 011 identity.
3. File 12 DRY_PID call mechanism; w1-lo-5 command
   names for N12:341/351.
4. Physical confirmation: PLC plate, racks 12/14/20/2,
   SW1 station/baud on both DH+ links.
5. Data Files list count (56 vs 35 exported) and F8
   float initial values.
6. Live vs file: confirm this export matches the
   running PLC before any cutover design (Phase 4).