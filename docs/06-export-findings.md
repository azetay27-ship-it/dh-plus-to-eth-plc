# 06 — Export Findings (CONVEYOR.PC5 + ASCII + IOC, 2026-12-29)

> Source folder: `/home/aeize/Documents/NILIT/DH Migrate/`
> Parsed output: `artifacts/llm-export/2026-12-29/parsed/`
> (raw copies in `artifacts/llm-export/2026-12-29/raw/`)
> Last updated: 2026-12-29

## 1. Export set as received

All dated 2026-12-29 11:04 (except the .RSP, 2026-12-16):

| File | Size | sha256 | What it is (verified) |
| --- | --- | --- | --- |
| CONVEYOR.PC5 | 679K | `06c480b2…d60` | Complete Program Save, ASCII, header `START PLC5_60 SERIES_A REV_F COMPLETE` |
| CONVEYOR.EAS | 504K | `ca6547ae…13b` | ASCII export, CSV/quoted (6,880 lines) |
| CONVEYOR.SY5 | 1.2M | `399a00ec…44e` | Fixed-column symbol database (6,886 lines) |
| CONVEYOR.SY6 | 1.4M | `72faaf91…c88` | Fixed-column symbol database (6,886 lines) |
| CONVEYOR.ERP | 159K | `1ab1e300…8f8` | Rung/address description export, CSV |
| CONVEYOR.EIC | 412 B | `c7c1d695…433` | Instruction comments (7 lines) |
| CONVEYOR.XML | 13K | `77198d73…1ce` | IOC export, `SoftwareRevision="7, 10, 00, 11"`, ExportDate 12/29/2026 11:04:51 |
| CONVEYOR.ESG | 0 B | `e3b0c442…b855` | Empty (sequencer export — program has no SFC sections) |
| CONVEYOR.FIX | 68K | `0e914a44…d97` | Binary (force-table related — not yet decoded) |
| CONVEYOR.FX2 | 123K | `ef5beefe…801e` | Binary (export auxiliary — not yet decoded) |
| CONVEYOR.RSP | 3.2M | `03bd53f3…936d6` | Working copy, unchanged after export |

## 2. Validation vs `docs/04-rsp-open-findings.md`

- [x] Header matches: PLC5_60 / SERIES_A / REV_F / COMPLETE.
- [x] Program files: 11 `LADDER` files (2–12) = 3,533 rungs,
      matching the raw `SOR` count exactly. Controller Properties'
      "Program Files 13" counts file numbers 0–12 inclusive
      (0 = project name `CONVEYOR`; 1 = no ladder section exported).
      Names from the PROJECT section:
      2 DESTINAT, 3 LINE, 4 `4_11_1_6`, 5 `4_11_7_11`,
      6 `4_14_4_16`, 7 ALARM_MMI, 8 REPORT, 9 SKIN,
      10 DRYERS, 11 VESLA7_8, 12 DRY_PID.
- [x] Data files: 35 `DATA` sections in the .PC5 (O, I, S, B3, T4,
      C5, R6, N7, F8, N9, N10, N11, N12, BT13, T14, N15, B16, B17,
      B18, T19, B20, N21, N22, N23, MG24, T25, B26, N27, B28, B50,
      N51–N55). Controller Properties reported 56 data files /
      10,297 words — the .PC5 omits defined-but-empty files;
      confirm against the Data Files list before quoting 56.
- [x] MSGs: **10**, not 7. The earlier Search Results pane hid three:
      File 6 Rung 295 (`MG24:10`) plus the known 146/147; full list:
      File 6 Rungs 146 (N12:220), 147 (N12:231), 295 (MG24:10);
      File 8 Rungs 1 (N12:341), 2 (N12:351);
      File 9 Rungs 94 (MG24:1), 97 (MG24:2);
      File 10 Rungs 64 (MG24:5), 67 (MG24:4), 179 (MG24:6).
      MSG destinations are **not on the rung** — they are encoded
      in the MG24 data file (each MG element is a setup record);
      decode MG24 or re-open Setup Screens in RSLogix 5.
      Note the EAS gives MG24:1 "READ FROM COMTEA", MG24:2
      "WRITE TO COMTEA", MG24:4/5 "Poly Read" — destinations are
      largely named in the symbol database, not the ladder.
- [x] Channels: `CONFIG $4:2` (1A), `$4:4` (1B), `$4:5` (2A),
      `$4:6` (2B), `$4:7` (serial) blocks present at the end of the
      .PC5, consistent with the Controller Properties screenshots
      (1A DH+ 57.6k node 2, 1B scanner 230.4k, 2A DH+ 230.4k node 2).
- [x] Parser: UNRESOLVED is empty on the real export; symbol
      resolution 1,414 of 2,010 distinct addresses via EAS.
      Rung comments (TITLE / RUNG DESCRIPTION) are attached to
      rungs in the parsed Markdown.
- [x] .RSP working copy re-hashed after export: unchanged.

## 3. IOC / XML chassis detail (now slot-accurate)

XML confirms the screenshot chassis table and adds per-slot modules:

- Chassis_1: Local, 1771-A1B (4 slots), Adapter PLC-5/60, Rack 0.
- Chassis_2: 1B I/O Scanner, 1771-A4B (16 slots), 1771-ASB Series B,
  Rack 12, Span 12/0–13/7.
- Chassis_4: 1B I/O Scanner, 1771-A4B, 1771-ASB Series B, Rack 14.
- Chassis_6: 1B I/O Scanner, 1771-A2B (8 slots), 1771-ASB Series B,
  Rack 20.
- Chassis_7: 1B I/O Scanner, 1771-A4B, 1771-ASB Series B, Rack 2.

Module census in XML (44 populated slots):
1771-IBN ×16, 1771-OBD ×16, 1771-IFE ×5, 1771-IFE/C ×2,
1771-OFE2/B ×2, 1771-IR/B ×2, 1771-IAD ×1.
The parser's `INDEX.md` channel section is still raw `CONFIG`
blocks — a slot-level Markdown from the XML is the next chunk
worth generating before the LLM sees I/O questions.

## 4. What this changes for the migration

- The MSG map is now **10 messages**, six via MG24 controls
  (COMTEA ×2, Poly ×2 + MG24:6, MG24:10) and four via N12
  controls — the N12 ones are the ones most likely tied to the
  DH+ channels; their Setup Screens still decide 1A vs 2A.
- File 2 (DESTINAT, 423 rungs) is the dispatcher: its last
  rungs JSR into Files 3–11 in order — read it first, then
  follow the JSR tree in INDEX.md.
- Symbol coverage is good but incomplete (1,414/2,010 distinct
  addresses); the remaining ~30% stay `[NO SYMBOL]` — do not
  let the LLM paper over them.

## 5. Still open

- MG24 setup decode (destination, type, length, path) — from
  RSLogix 5 Setup Screens or a MG24 record decoder.
- Data Files list count (56 vs 35 exported) and F8 float
  initial values (scientific notation in DATA section).
- .FIX / .FX2 contents (binary export auxiliaries).
- Physical confirmation (plate, racks, SW1) — export proves
  the file, not the line.