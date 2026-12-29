# 05 — LLM Export Plan: CONVEYOR.RSP → .PC5 + ASCII → Markdown/JSON

> Verdict on the proposal (2026-12-29): **Agree, with corrections.**
> The exports are right; the parsing rules need three fixes before a
> local LLM is fed anything (see §1). Nothing here runs until an
> actual export exists — `CONVEYOR.RSP` is still the source of truth.
> Last updated: 2026-12-29

## 1. Corrections to the proposal

1. **`.PC5` is ASCII, not a memory dump to skim.** Per RSLogix 5
   Getting Results Guide (LG5-GR002), a `.PC5` has six sections:
   program header (`START PLC5_60 SERIES_A REV_F COMPLETE`),
   DATA tables, PROJECT (names), program files (`LADDER n` /
   SFC / structured text), FORCE table, and channel configuration.
   A parser must walk those sections — `strings` output will mangle
   rung boundaries. Rungs are `SOR … EOR`; instructions are
   mnemonics (`XIC`, `XIO`, `OTE`, `MSG`, `TON`, …) with operands.
   Symbols in a `.PC5` are capped at 20 characters — do not expect
   long names to survive.
2. **Symbol resolution is only as good as the database.** The ASCII
   export carries address → symbol → description, but a 2001-era
   program may leave many addresses unnamed. Parser rule: annotate
   `[address | SYMBOL — description]` when present, keep the raw
   address and flag `[NO SYMBOL]` when absent. **Never invent a
   symbol.** A hallucinated name is worse than a bare `B3/12`.
3. **"Strip zeros" needs a referenced-set rule, not a value rule.**
   `.PC5` DATA sections list initial values for whole files
   (e.g. `DATA B3:7`). Zero is a valid initial value (a timer
   preset of 0, a cleared latch, a recipe default). Strip only
   addresses that are (a) never referenced by any rung, data-file
   cross-reference, MSG, timer/counter preset/acc, or sequencer
   init, **and** (b) not marked as a setpoint/recipe range in the
   ASCII export. Always keep the file's defined range
   (`DATA B3:7` = addresses 0–7) as metadata, even when values
   are elided.

What was already right in the proposal:
- Complete Program Save, all export options checked — verified
  against the Siemens / Honeywell export guides and LG5-GR002.
- `Tools > Database > ASCII Export` with RSLogix 5 A.I. / AB 6200 /
  CSV tabs — verified. Prefer **RSLogix 5 A.I.** for round-trip
  fidelity; use CSV only for spreadsheet review (CSV may need
  reformatting before re-import).
- `Tools > Database > Export IOC Data` for chassis/rack/module —
  verified (menu label confirmed; output extension varies by
  build — record what the dialog actually writes, `.XML` or `.CSV`).
- Split by program file + master INDEX with JSR call tree, and
  never feed raw `.PC5` alone — keep as the core design.

## 2. Export (test PC, from the working copy — read-only intent)

Open `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP` in
RSLogix 5 7.10.00 CPR7. Do not go online. Export into a new folder,
e.g. `artifacts/llm-export/2026-12-29/raw/`:

1. **Logic + data (.PC5)**
   - `File > Save As` → tick **Export Database** (if greyed, first
     select `X5` as Save-as-type to un-grey it, then switch back)
     → Export File Type **A.B. 6200** → Save-as-type
     **Library Files (*.PC5)** → Save.
   - In **Export PC5 Format**: **Complete Program Save**, check
     **all** export options (documentation/comments included).
   - Verify on disk: first line starts `START PLC5_60 SERIES_A
     REV_F COMPLETE`; record `sha256sum`, size, and the export
     date. A header naming a different processor/series/revision
     means the export came from a different project — stop.
2. **Symbols / descriptions**
   - `Tools > Database > ASCII Export` → **RSLogix 5 A.I.** tab
     (and, if a spreadsheet view is wanted, a second CSV export).
     Export entire database: address descriptions, symbols,
     rung comments, page titles, instruction comments.
   - Record filename, format, and `sha256sum`.
3. **I/O hardware layout**
   - `Tools > Database > Export IOC Data` → save in the same raw
     folder. Record the actual extension the dialog used.
4. **Do not save the .RSP** after exporting. Re-hash the working
   copy; it must still be `03bd53f3…936d6`.

Expected shape for this program (from `docs/04-rsp-open-findings.md`):
13 program files, 56 data files, chassis: local 1771-A1B +
remote 1771-A4B (racks 12, 14, 2) + 1771-A2B (rack 20) via
1771-ASB Series B; channels 0 (DF1 19.2K), 1A DH+ 57.6k node 2,
1B R/O scanner 230.4k, 2A DH+ 230.4k node 2, 2B inactive.
An export that does not match these counts is not "the conveyor
program" — check before parsing.

## 3. Parser (implemented: `src/llm/pc5_to_markdown.py`)

Input: one `.PC5` + one ASCII export (A.I. or CSV).
Output under `artifacts/llm-export/<date>/parsed/`:

- `INDEX.md` — header (processor/series/revision, COMPLETE),
  program-file list with type + rung count, JSR call tree
  (caller → callee, by file/rung), MSG index (file/rung,
  control address, destination as resolved later from Setup
  Screens), data-file range table, channel summary, chassis
  summary (from IOC export when present).
- `LADDER-<n>-<name>.md` — one file per program file:
  header, channel/data context, then each rung as
  `Rung <n>: IF … THEN …` with inline symbol resolution,
  rung comments and instruction descriptions preserved.
- `DATA.md` — per data file: defined range, referenced
  addresses only (initial values kept for referenced addresses;
  zero/unreferenced elided with an explicit elision note).
- `<name>.json` sidecars per program file — same rung data in
  structured form (rung, instructions, operands, resolved
  symbols, comments) for machine use.
- `UNRESOLVED.md` — every address seen with no symbol, every
  rung the parser could not classify, every section it did
  not recognise. Silence here means the parser, not the
  program, is wrong.

Rules the parser must obey:
- Never reorder, renumber, or drop a rung. Rung numbers are
  evidence (e.g. LAD 6 rungs 0146/0147 MSG, 0148–0151 status).
- Preserve `SOR`/`EOR` boundaries; parallel branches stay
  visible as separate elements, not flattened into one IF.
- Symbol lookup is exact-address first, then word/bit form
  (`B3/12` → symbol for `B3/12`; `N7:220` → symbol for `N7:220`).
  No fuzzy matching.
- Data stripping uses the referenced set built from *all*
  program files plus timer/counter/sequencer operands —
  never from one file alone.
- Every output file names its source `.PC5` hash and export
  date. An LLM chunk without provenance is not quotable.

## 4. Validation before any LLM sees it

- [ ] Header matches PLC5_60 / SERIES_A / REV_F / COMPLETE.
- [ ] Program-file count = 13 and data-file count = 56
      (or the difference is explained in UNRESOLVED.md).
- [ ] MSG count in INDEX.md ≥ 8 and includes File 6 Rungs 146
      and 147 (the count the raw search pane hid).
- [ ] Chassis/channel summary matches `docs/04-rsp-open-findings.md`
      (1A 57.6k node 2, 2A 230.4k node 2, 1B scanner, 2B inactive).
- [ ] Spot-check 3 rungs against RSLogix 5 screenshots:
      symbol text, rung number, and operand order identical.
- [ ] Re-hash the `.RSP` working copy after export — unchanged.

Only after these pass: feed the LLM `INDEX.md` first, then the
specific `LADDER-<n>-*.md` / `DATA.md` chunks a question needs —
never the whole parsed set by default, and never raw `.PC5`.

## 5. Open questions

- Are symbols actually present for the MSG/HMI addresses?
  (Answered by the first ASCII export — if sparse, the LLM
  chunks stay mostly raw addresses, and that is the truth.)
- Does the `.PC5` channel section carry the same 1A/2A node-2
  configuration as Controller Properties showed? (Diff in
  validation; a mismatch means export vs file disagree.)
- Which program files are JSR targets vs straight-line LAD?
  (Answered by the JSR tree in INDEX.md — drives reading order.)