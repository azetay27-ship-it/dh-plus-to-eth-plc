# 02 — Data Collection Steps (Conveyor Pilot)

> Purpose: turn `docs/01-baseline-inventory.md` rows from `UNKNOWN`/`STATED`
> to `VERIFIED` with evidence, without changing anything live.
> This is a **read-only** procedure. No download, no edit, no mode change,
> no IP assignment until every step is recorded and checked.
> Last updated: 2026-12-29

## 0. Rules before step 1

1. **Read-only first.** Observe, photograph, screenshot, copy — do not
   download a program, force I/O, edit a rung, change a switch, or move a
   keyswitch. If a step asks to "open", open a *copy* of a backup, never
   the live program, unless the step says otherwise.
2. **One source per fact.** Every `VERIFIED` cell in the inventory needs a
   source named in the row: photo filename, screenshot filename, screen
   title + date, or document name. "I saw it" is not a source.
3. **Record UNKNOWN, not a guess.** If a field is not visible, write
   `UNKNOWN` and note where it should be. Do not fill from memory.
4. **Evidence naming** — save under `artifacts/evidence/`:
   `YYYY-MM-DD_<ID>_<type>.<ext>`
   e.g. `2026-12-30_CV-PLC-01_plate.jpg`,
   `2026-12-30_FACTORYPC_rslinx-about.png`,
   `2026-12-30_CV-PLC-01_msg-crossref.png`.
   Hash every backup file you copy: `sha256sum <file>`, record the hash.
5. **Order matters.** Factory PC → PLC identity → DH+ trunk → ladder/MSG →
   HMI → Ethernet. Later steps reference IDs from earlier ones (PLC ID,
   DH+ station, program name). Do not skip ahead.
6. **Stop and ask** if anything contradicts the stated pilot facts
   (MSG+HMI only, no DH+ needed by PLC itself, unmanaged switch). One
   contradiction (e.g. an ASB) reopens the decision — note it, don't
   silently fix it.

---

## Phase 1 — Factory PC (software, versions, backups)

Goal: fill inventory §3 (software/comms) and §1 program column.

### 1.1 Machine identity
- Record: hostname, logged-in user, OS + version
  (Settings → About, or `systeminfo` on Windows).
- Record whether this PC is the only programming/HMI workstation, and
  who else uses it / on which shift.
- Evidence: screenshot of Settings → About.

### 1.2 RSLinx
- Open RSLinx Classic. Record version: **Help → About RSLinx Classic**.
  Screenshot it.
- In **RSWho / Workstation Explorer**, note the driver type(s) configured
  (e.g. DH+ driver, EtherNet/IP driver) and each driver's status.
- For each configured driver, list every node shown: name, protocol,
  address/station or IP, status. Screenshot the full node list — scroll
  and capture every page; a partial list is a wrong list.
- Note the live path to the conveyor PLC(s): driver → node → PLC name.
  This is the source for inventory §2 "Depends on".
- Do **not** add, delete, or reconfigure any driver.

### 1.3 RSLogix 5
- Confirm RSLogix 5 is installed: Start menu / installed programs.
  Record version: **Help → About RSLogix 5** (or the version shown in
  the splash/about box). Screenshot it.
- If not installed: write `UNKNOWN / not installed` — do not install
  anything during data collection.
- Record the folder(s) where programs/backups live (full path, e.g.
  `D:\Backups\PLC\...`). List only — do not open the live program yet.

### 1.4 Backup inventory (no opening yet)
- List every file in the backup folder(s) related to conveyor:
  filename, extension (`.RSS`, `.RS5`, `.RSD`, other), size, modified
  date. Sort by modified date, newest first.
- Copy the newest conveyor backup to a working folder
  (`artifacts/evidence/` or a scratch copy — never overwrite the original).
  Compute `sha256sum` of the copy and of the original; record both hashes.
  Different hashes = copy is corrupt or original changed — note it.
- Record: does a backup exist for *every* conveyor PLC found in 1.2?
  A PLC with live data but no backup file is a gap — mark it, don't assume
  RSLinx "has" the program.

Done when: inventory §3 RSLinx/RSLogix rows can be marked with version +
location, and §1 program column has filename + hash + modified date.

---

## Phase 2 — PLC identity (on site, physical)

Goal: fill inventory §1 for each conveyor PLC found in Phase 1.

For **each** PLC, one pass, in this order:

### 2.1 Location and chassis
- Record line/area, panel/rack ID, and how it is labelled on site.
  Photograph the rack label and the whole chassis.
- Photograph the CPU front label: catalog number (e.g. `1785-L40`,
  `1785-L80`, `1785-L80E`), serial number, revision if shown.
  Record exactly as printed — do not "correct" a model from memory.

### 2.2 Chassis and I/O
- Photograph every slot, left to right. Record per slot: module catalog
  number (e.g. `1771-IB`, `1771-OQ`), and any blanking plate.
- Note chassis size (slots filled / total), backplane, and any remote
  I/O adapter in the rack (e.g. `1771-ASB`) — an ASB here contradicts
  "no DH+ needed" and must be flagged, not hidden.

### 2.3 CPU state
- Record keyswitch position (RUN / REMOTE / PROGRAM) and all LED states
  (RUN, FAULT, I/O, channel LEDs) as seen. Do not move the keyswitch.
- Note battery: present / age / replace-by date if labelled; photograph.
- Record SW1 (DH+) switch positions as seen — station number and baud
  bits — photograph the switch assembly. Record exactly; do not flip
  a switch to "check".
- If an Ethernet port is present on the *current* CPU, note the label /
  hardware address. On a non-E CPU this step is "no Ethernet port".

### 2.4 Firmware (software side, read-only)
- Via RSLinx/RSWho from Phase 1.2, or RSLogix 5 **Who Active** if already
  open: record processor type, firmware version, and program name shown.
  Screenshot it. Never download.

Done when: every conveyor PLC has an ID (`CV-PLC-01`, `CV-PLC-02`, …),
catalog, firmware, chassis/slot table, DH+ station/baud as seen, and
evidence photos filed by that ID.

---

## Phase 3 — DH+ trunk walk

Goal: fill inventory §2. Proves or breaks G4 ("no DH+ needed by PLC itself").

1. Start at one conveyor PLC (Phase 2). Trace the DH+ trunk cable from
   its 1A port: photograph each connection, junction, and terminator
   (150 Ω at each end of the trunk). Note trunk length estimate only
   if measured — otherwise `UNKNOWN`.
2. Walk node by node: for each node record device type, DH+ station
   number (from its switch assembly or label — photograph it), baud as
   set, and what it serves (PLC, HMI, panel, printer, ASB).
   Cross-check station numbers against the RSLinx node list from 1.2 —
   list any node on site but not in RSLinx, and vice versa.
3. For each node, state its target after migration: `Ethernet (5/80E)`,
   `Bridge via 5/80E Ch.1A/1B`, or `Stays on DH+` — with one-line reason.
   Any node other than the conveyor PLC itself must be explicitly
   explained; "none" is only valid if the walk found none.
4. Record termination at both ends, trunk condition, and any spare taps.
   Do not re-terminate or re-cable during collection.

Done when: every DH+ node is a row, station/baud match both the physical
switch and RSLinx, and G4 is either confirmed or flagged with the
exception row(s).

---

## Phase 4 — Ladder, data tables, MSG (read-only, backup copy only)

Detailed open-the-file checklist (exact dialogs, fields, screenshots):
`docs/03-open-rsp-checklist.md` — follow it step by step.

Goal: fill ladder baseline + MSG map. Work on the **backup copy** from
1.4, not the live program.

1. Open the newest backup copy in RSLogix 5. Record: program name,
   processor type, firmware required, scan time shown, and whether the
   file opens cleanly (any warnings — record them verbatim).
   Screenshot the controller info screen.
2. **Cross-reference first:** search every `MSG` instruction. One row per
   MSG: routine, rung, source PLC/station (DH+) or node, destination
   PLC/station, data type (integer/float/string), length, error bits
   handled, and any timer/counter gating it. Screenshot each MSG rung
   plus its cross-reference list. This becomes `docs/02-data-and-msg-map.md`.
3. Data tables: record file sizes and free space shown for B3/N7/F8/S2
   (as applicable) and whether they fit the 5/80E limits (64K total,
   56K per program file, 32K per data-table file — verify in
   1785-UM012, do not trust this note alone). Note any file that is
   nearly full.
4. Comms-adjacent logic only: channel-fault rungs, MSG error handling,
   forced I/O, program-mode logic. Record rung numbers and a one-line
   description — do not rewrite control logic during collection.
5. Compare live vs backup: note program version/date shown in the live
   session (Phase 1.2) against the backup's. If live ≠ backup, record
   both versions — the backup is not the baseline until this is resolved.
6. Save nothing back to the PLC. Close without downloading.

Done when: MSG map has one row per MSG with destination, ladder baseline
has controller info + comms-rung list, and live-vs-backup match is
recorded.

---

## Phase 5 — HMI

Goal: prove what "HMI data" means before any Ethernet HMI work.

1. Identify the conveyor HMI: vendor, model, panel ID, firmware version
   (from its About/settings screen — photograph it).
2. Record its comms path as configured: DH+ station, or RSLinx driver,
   or IP — exactly as shown in its configuration. Screenshot it.
3. List the data it uses: read tags/addresses and write tags/addresses
   (from the HMI project/screen list). One row per address that crosses
   the PLC boundary. Do not edit screens.
4. Note who uses it, on which shifts, and what a loss of HMI comms
   means operationally (line stops? operator workaround?).

Done when: HMI row(s) in the MSG/HMI map have source, address, direction,
and current path — no "HMI data" left as a phrase.

---

## Phase 6 — Ethernet readiness

Goal: fill inventory §4. No IP is assigned in this phase.

1. Factory PC: record IP address, subnet mask, gateway, DNS
   (`ipconfig /all` — screenshot the output). Record the network the
   factory PC and HMI actually use.
2. Switch: record make/model, physical location, and which ports serve
   the factory PC, HMI, and (future) conveyor 5/80Es. Photograph the
   switch label and port layout. Confirm it is unmanaged (no web UI /
   management IP) — write that down, it is a constraint, not a defect.
3. Check IP use: `ping` the gateway and the HMI/factory-PC IPs; record
   results. List any IPs already in use that a 5/80E must not take.
   Reserve one free IP per conveyor 5/80E and record it as `RESERVED —
   not yet assigned` until the cutover window.
4. Confirm cable path: a physical 10BASE-T (or better) run from switch
   port to each future 5/80E Ch.2 RJ45 location. Note length if known,
   otherwise `UNKNOWN`.

Done when: subnet/gateway, switch + ports, and reserved IPs are recorded;
nothing is plugged into a 5/80E yet.

---

## Phase 7 — Compile, verify, hand back

1. Fill `docs/01-baseline-inventory.md` from Phases 1–6. Mark a cell
   `VERIFIED` only if its source (photo/screenshot/hash) is filed.
2. Re-check every `STATED` pilot fact against evidence. Downgrade any
   fact that evidence contradicts — keep the contradiction visible.
3. List remaining `UNKNOWN`s explicitly; if a Phase 4/5 item is missing,
   the MSG/HMI map is not done, however green the PLC LEDs look.
4. Report back in this format (one block per phase, not a prose dump):

   ```
   Phase 1 Factory PC: [versions, backup files + hashes, gaps]
   Phase 2 PLC identity: [CV-PLC-xx: catalog, firmware, chassis, DH+ station/baud]
   Phase 3 DH+ trunk: [nodes found, G4 confirmed / exceptions]
   Phase 4 Ladder/MSG: [program match, MSG count, comms rungs]
   Phase 5 HMI: [model, path, addresses]
   Phase 6 Ethernet: [subnet/gateway, switch/ports, reserved IPs]
   UNKNOWNs left: [...]
   ```

5. Only then: update `HANDOFF.md` / conveyor `HANDOFF.md` and the
   conveyor RUNBOOK cutover steps. Data collection alone changes no
   live system.

## What "ask for data" means from now on

When I ask for data, I will ask in the Phase format above — one phase,
the exact fields, the evidence to file — and wait for that phase before
asking the next. If you send data in that format, it goes straight into
the inventory as `VERIFIED` with your source noted. If a field is not
visible on site, say `UNKNOWN` and where you looked; never estimate a
station number, baud, or IP.