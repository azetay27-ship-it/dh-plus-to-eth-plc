# 03 — Open `CONVEYOR.RSP` Checklist (Test PC, RSLogix 5)

> One job: open the working copy, read what the file says about the
> conveyor PLC, and capture evidence. Change nothing.
> Working copy: `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP`
> (sha256 `03bd53f3a43d338749961a847d370171ea9fcd97fae78e688b37e15757e936d6`)
> Last updated: 2026-12-29

## Before opening

- [ ] Confirm you are opening the copy above, **not** the USB original.
      Never save over the original. If RSLogix prompts to save on close,
      answer No — or save only to a new filename in a scratch folder.
- [ ] Record the open date/time and the PC you used (test PC, RSLogix 5
      7.10.00 CPR7). Screenshot the RSLogix 5 **Help > About** box first
      if you have not already — that proves the version in use.
- [ ] Stay offline. Do not click Download, Upload, Go Online, or any
      Online edit. This phase reads the file as saved, not the live PLC.

## Step 1 — Open and note the first impression

1. File > Open, select the copy. Wait for the program tree to load.
2. Record verbatim, in order:
   - Any warning / error dialog on open (e.g. file created by older
     revision, missing symbol file, checksum warning). Screenshot each
     dialog *before* clicking OK. "Opened cleanly" is also a record.
   - The project/program name shown in the title bar and in the tree.
3. Screenshot the main window with the program tree visible. This is
   the evidence that the file is readable in 7.10.00 CPR7.

Done when: open result (clean / warnings listed) is recorded with a
screenshot. A file that will not open in 7.10.00 is a finding, not a
failure — stop and report it.

## Step 2 — Controller / processor identity

Open the controller properties: look for **Controller > Properties**
(or the equivalent **File > Controller Properties** / controller icon
in the tree — the label varies by build; screenshot whichever you use).

Record every field visible on each tab, exactly as shown:

- Processor Type (catalog designation, e.g. PLC-5/40, PLC-5/80,
  PLC-5/80E — record what it says, do not guess from the file name)
- Series and Revision (firmware family / PROM revision)
- User Program Name
- Processor Node Address, if shown (DH+ station / node number)
- Chassis Type and I/O Rack Numbers, if shown

Screenshot each tab. These fields fill inventory §1 (catalog, firmware
required, DH+ station) from the *file* — mark them `FILE` until the
physical plate / live PLC confirms them.

Then, from the same area, note if the dialog shows:
- Total program/data-table size and free space, if displayed
- Any channel configuration summary, if displayed

Do not change any field. Cancel/Close without OK if a dialog edits
something on OK — or screenshot, then Close, and verify nothing saved.

## Step 3 — Channels / comms configuration

1. Find the channel configuration view (I/O Configuration / channel
   configuration in the tree, or the channel tabs in controller
   properties — screenshot the entry point you use).
2. For **each channel** (1A, 1B, 2, and serial if present), record:
   mode/type as configured (DH+, Remote I/O adapter/scanner, Ethernet,
   serial/DF1, Disabled), and any station/baud/IP shown.
3. Screenshot every channel tab. This is the file's own claim about
   whether this PLC used DH+ — compare it against the physical SW1
   reading and the RSLinx node list before believing any one of them.
4. Note explicitly: does the file configure Ethernet at all? If not,
   that is expected for the current (pre-5/80E) program — record
   "No Ethernet configured in file" rather than assuming it.

## Step 4 — I/O configuration

1. Open I/O Configuration. Record the rack layout as configured:
   rack numbers, slot numbers, and module catalog numbers as shown
   (e.g. 1771-IB, 1771-OQ, 1771-ASB). Screenshot each rack page.
2. Note any remote I/O adapter (ASB) and its addressing — an ASB in
   the file is a DH+ dependent even if the PLC itself looks local.
3. Compare (do not reconcile yet) against the physical chassis walk
   (Phase 2). File vs physical mismatches go in the UNKNOWNs list.

## Step 5 — MSG inventory (the main prize)

1. Use the cross-reference / find for the **MSG** instruction
   (Cross-Reference or Find/Replace search for MSG — screenshot the
   search settings you use). Do not use Find & Replace to edit.
2. For **every** MSG found, record one row:
   - Program file / routine and rung number
   - Local / remote destination as configured (DH+ station or node
     name / path shown in the instruction)
   - Data type (integer, float, string, etc.) and length/count
   - Source and destination addresses (B3/N7/F8 etc.)
   - Error handling: which error bits are tested, any timer/counter
     gating the MSG, any retry logic
   Screenshot each MSG rung at readable zoom, plus its cross-reference
   entry. A row without a screenshot is not done.
3. Also record MSG-adjacent instructions on those rungs only
   (BTR/BTW if present in comms routines). Control-logic rungs outside
   comms stay out of this phase.

## Step 6 — Data tables and comms-adjacent logic

1. Data Files view: record file sizes / free space for B3, N7, F8, S2,
   T4, C5 (as applicable), from the data-file list. Screenshot it.
   Flag any file near its limit — the 5/80E ceiling is 64K total,
   56K per program file, 32K per data-table file; verify against
   1785-UM012, do not trust this note alone.
2. Comms-adjacent rungs only: channel-fault tests, MSG error handling,
   forced I/O, program-mode logic. Record rung numbers + one line each.
3. Do not open or edit every data file. This phase proves fit and
   comms behaviour; full data-table audit is a later phase.

## Step 7 — Close and hand back

- [ ] Close **without saving** (or save only a new scratch copy).
      Re-check the working copy's sha256 afterwards if you saved
      anything — it should still be `03bd53f3…936d6` if untouched.
- [ ] Report back in this format:

  ```
  Open: clean / warnings: [...]
  Processor (from file): type=..., series=..., revision=...,
    program name=..., node address=..., chassis/racks=...
  Channels (from file): 1A=..., 1B=..., 2=..., serial=...,
    Ethernet configured? yes/no
  I/O (from file): racks/slots/modules [...], ASB? yes/no
  MSG: N found — routines/rungs, destinations, types/lengths
    (screenshots filed per MSG)
  Data files: B3=..., N7=..., F8=..., S2=... (free space)
  Mismatches vs physical/RSLinx so far: [...]
  UNKNOWNs left: [...]
  ```

- [ ] Only then update `docs/01-baseline-inventory.md` (§1 processor
      columns, §3 open-test row). File-derived facts stay marked
      `FILE` until Phase 2/3 (physical + RSLinx) confirms them.

## What we do NOT need from this open

- No live download/upload, no online monitoring, no rung edits.
- No full ladder read-through — MSG and comms-adjacent rungs only.
- No I/O forcing, no mode changes, no "while I'm here" fixes.
  Everything else waits for Phases 2–3 and the MSG/HMI map.