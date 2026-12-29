# RSLogix 5 / `.RSP` — Reading the Conveyor Backup

Topic depth for `dh-plus-to-eth-plc`. Full read-only procedure:
`docs/02-data-collection-steps.md` Phase 4; step checklist:
`docs/03-open-rsp-checklist.md`.

## File identity
- `.RSP` = RSLogix 5 / PLC-5 source project (OLE Compound Document).
  `.RSS` = RSLogix 500 / SLC-500. Renaming does not convert either;
  confirm from header/controller info, not extension alone.
- `file` on a real `.RSP` shows `Composite Document File V2` with
  `Name of Creating Application: RSLogix 5` and project name, created /
  last-saved dates. Record those plus `sha256sum` before opening.
- The `PROCESSOR` OLE stream (`olefile` + `openstream(['PROCESSOR','ObjectData'])`)
  carries a plain string like `RSI RSLogix 5 revison 7.10.00.11` —
  corroborates the editor revision that wrote the file without opening
  it in RSLogix 5. Processor type/series is binary-coded in the same
  stream; do not decode it speculatively — read it in Controller Properties.
- `CFG HOLDER` / `IO HOLDER` / `PROGRAM FILES` / `DATA FILES` streams
  exist per project; their contents are the channel, I/O, program, and
  data-table sections RSLogix 5 displays. Presence of a stream is not
  proof of its configured values.

## Opening — test PC only, copy only
1. Work on a hash-verified copy (same `sha256sum` as source). Never open
   and save over the USB/original. Close without saving; if you save,
   save a new scratch filename and re-hash the original.
2. Screenshot Help > About first (RSLogix 5 7.10.00 CPR7 in this project)
   — both RSLogix 5 and RSLogix 500 had 7.10/CPR7 releases, so the
   About box title, not the number, identifies the editor.
3. Record open warnings verbatim before clicking OK. A file that will
   not open in the installed revision is a finding, not a failure.

## What to read, in order
1. **Controller > Properties** (label varies by build; screenshot the
   entry point): Processor Type, Series, Revision, User Program Name,
   Processor Node Address, Chassis Type, I/O Rack Numbers. Mark these
   `FILE` — file-derived, until plate / live PLC confirms.
2. **Channel configuration**: per channel 1A/1B/2/serial — mode as
   configured (DH+, Remote I/O, Ethernet, DF1, Disabled) + station/
   baud/IP. State explicitly whether Ethernet is configured at all.
3. **I/O Configuration**: rack/slot/module catalog as configured;
   flag any 1771-ASB — a DH+ dependent even if the PLC looks local.
4. **MSG inventory**: cross-reference / Find for MSG only (no Find &
   Replace edits). One row per MSG: routine+rung, destination as
   configured, type+length, source/destination addresses, error bits,
   gating timer/counter, retries. Screenshot rung + cross-ref entry.
5. **Data Files**: sizes/free space for B3/N7/F8/S2/T4/C5 as applicable;
   flag near-limit files against 5/80E ceilings (64K total, 56K per
   program file, 32K per data-table file — verify in 1785-UM012).
6. Comms-adjacent rungs only (channel faults, MSG errors, forces,
   program-mode logic). No full ladder read-through, no live
   download/upload, no online edits, no I/O forcing in this phase.

## Running RSLogix 5 on a Linux machine
- Wine (11.x Staging on the current host) can plausibly open an `.RSP`
  offline — RSLogix 5 is a 32-bit Windows 2000/XP-era app — but it is
  unproven until the installer + licence are installed in a clean
  prefix. Live DH+/Ethernet work needs RSLinx drivers + FactoryTalk
  services inside Wine, which is flakier than the offline open.
- Alternative: KVM/QEMU Windows VM (check `/dev/kvm`, `qemu-system-x86_64`)
  with a Windows licence + same installer. More faithful, heavier.
- Default: keep the lab/factory Windows PC as the live source of truth;
  use Linux/Wine only for offline MSG/ladder reading, or not at all.
  A test PC with nothing configured in RSLinx proves nothing about the
  factory PC's live driver/node list — capture RSWho there.

## `.PC5` export format (real, not textbook)
- Header is `START PLC5_60 SERIES_A REV_F COMPLETE`; sections in order:
  `DATA`, `PROJECT`, `LADDER n`, `FORCE`, `CONFIG $4:x` (channel
  configuration, encoded — not human-readable channel names).
- `DATA` values live on `% LABEL %` lines: `% O:000 % 0X2900 …`,
  `% T4:1 % 0X0279 3600 0` (CTL/PRE/ACC), `% MG24:1 %` followed by
  bare continuation lines. Parse the base word from the label and
  fill sequentially; hex `0X` and decimal both occur, F8 floats use
  scientific notation. `DATA O:277`, `DATA I:277`, `DATA S:127`
  have no file number before the colon; `DATA BT13:22`, `DATA MG24:20`
  have two-letter types. B/S/I/O words are 16-bit packs (B3/12 is
  word 0 bit 12, not word 12).
- A Complete Program Save exports 11 `LADDER` sections (files 2–12)
  and 35 `DATA` sections even when Controller Properties reports
  13 program files / 56 data files: file 0 is the project name,
  file 1 has no section, and defined-but-empty data files are
  omitted. Reconcile, don't average.
- Rung comments are `% Rung: n %` plus `TITLE:` / `RUNG DESCRIPTION:`
  free-text lines before the next `SOR`; free text starting `FORCE:`,
  `START`, or `DATA` is still comment, not a section header — only a
  whole-line `FORCE` or `CONFIG $` switches section.
- MSG setup is encoded in `MG24`: each MG control (MG24:1, :2, :4…)
  is one setup record in the MG24 DATA section; the ladder rung
  shows only the gating contact and the control address. Decode
  MG24 or re-open Setup Screens for destination/type/length/path.
- ASCII export companions: `.EAS` is quoted CSV with description
  split across several trailing fields (join them; symbol is field
  3); `.SY5`/`.SY6` are fixed-column versions of the same database;
  `.XML` (IOC) carries per-slot `ModuleType`/`Description` — the
  only slot-accurate I/O source short of the physical rack.
