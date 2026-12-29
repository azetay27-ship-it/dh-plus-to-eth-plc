---
name: dh-plus-to-eth-plc
description: Use when working on Nilit project Migration from DH+ to Ethernet PLC (dh-plus-to-eth-plc).
version: 1.1.0
metadata:
  hermes:
    tags:
      - nilit
      - plc
      - dh-plus
      - ethernet
      - migration
    related_skills:
      - obsidian
      - nilit-workflow
---

# Migration from DH+ to Ethernet PLC (`dh-plus-to-eth-plc`)

> Migrate plant PLC communications from legacy Data Highway Plus (DH+) to Ethernet.

## Surfaces
- **Local Repo:** `/home/aeize/Projects/dh-plus-to-eth-plc`
- **GitHub:** `git@github.com:azetay27-ship-it/dh-plus-to-eth-plc.git`
- **Obsidian Brain Hub:** `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`

## Reading Order (Always Do First)
1. `/home/aeize/Projects/dh-plus-to-eth-plc/HANDOFF.md` — authoritative current state, blockers, and next steps.
2. `/home/aeize/Projects/dh-plus-to-eth-plc/AGENTS.md` — hard guardrails and verification checklist.
3. `/home/aeize/Projects/dh-plus-to-eth-plc/RUNBOOK.md` — build, run, verify, and rollback procedures.
4. `docs/00-MISSION.md`, then `docs/01-baseline-inventory.md` and `docs/02-data-collection-steps.md` — mission/gates, verified baseline, and the read-only evidence procedure. For the backup-open phase, also `docs/03-open-rsp-checklist.md` and skill `references/rslogix5-rsp.md`.
5. `references/` in this skill folder — detailed specs, tables, or protocol notes.
6. `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md` — cross-project links, stakeholders, and historical logs.

## Mission-First Workflow

1. Start with the mission, not hardware: state what moves (PLC-to-PLC MSG, HMI, programming, I/O), what stays, and the pilot line. Use a roast pass when no `roast-me` skill exists — challenge the slogan version of the task ("move data to Ethernet") against the per-node facts before writing scope.
2. Gate design on G1-G7 (system boundary, CPU models/firmware, what moves, DH+ dependents, software/backups, Ethernet subnet/switch, pilot window/owner/rollback authority). No IP assignment, ladder edit, or CPU swap until the relevant gates are answered; mark answers `STATED` until checked on site, `VERIFIED` only with a named source.
3. Prove the pilot pattern on one line (Conveyor first), then replicate one dependent line at a time. Never migrate two dependent PLCs at once.
4. Close DH+ only after every dependent node is proven on Ethernet and acceptance is signed per PLC.

## Data-Collection Workflow

Ask one phase at a time and wait for it before asking the next — later phases reference IDs (PLC, DH+ station, program) from earlier ones. Full procedure: `docs/02-data-collection-steps.md`.

1. Factory PC / lab PC first: RSLinx version + RSWho driver/node list, RSLogix 5 presence/version, backup folder inventory. Distinguish lab/test PC from line PC — software present on one proves nothing about the other.
2. PLC identity on site: plate catalog/serial, slot-by-slot I/O, keyswitch/LEDs as seen, SW1 DH+ station/baud, battery. Photograph; flip nothing.
3. DH+ trunk walk: every node, station, baud, terminator, cross-checked against RSWho. One unlisted dependent (ASB/remote chassis/panel) reopens the "no DH+ needed" decision.
4. Ladder/MSG on a **copy** of the newest backup only: controller info, one row per MSG, comms-adjacent rungs, live-vs-backup match. Never open-and-save the original (USB) file; hash original and copy with `sha256sum`. Facts read from the file are `FILE`, not `VERIFIED`, until the physical plate / live PLC confirms them.
5. HMI: model/firmware, comms path as configured, every address crossing the PLC boundary, read and write separately.
6. Ethernet: `ipconfig /all` on the actual PCs, switch model/ports, reserve one free IP per 5/80E — assign none yet.
7. Compile into `docs/01-baseline-inventory.md`, downgrade any `STATED` fact the evidence contradicts, then update HANDOFF/RUNBOOK.

Evidence rule: file under `artifacts/evidence/` as `YYYY-MM-DD_<ID>_<type>.<ext>`; a `VERIFIED` cell without a photo/screenshot/hash source is still a guess.

## LLM Export Workflow (.RSP → .PC5 + ASCII → Markdown/JSON)

Plan: `docs/05-llm-export-plan.md`; parser: `src/llm/pc5_to_markdown.py`. Export from a hash-verified copy, offline, into `artifacts/llm-export/<date>/raw/`:

1. `File > Save As` → tick **Export Database** (select `X5` first if greyed, then switch back) → Export File Type **A.B. 6200** → Save-as-type **Library Files (*.PC5)** → **Complete Program Save**, all export options checked. Verify first line `START PLC5_60 SERIES_A REV_F COMPLETE` and record sha256 — a different processor/series/revision means a different project.
2. `Tools > Database > ASCII Export` → **RSLogix 5 A.I.** tab (CSV only for spreadsheet review; it may need reformatting for re-import). Export the entire database: addresses, symbols, rung comments, page titles, instruction comments.
3. `Tools > Database > Export IOC Data` into the same folder; record the actual extension written (`.XML` or `.CSV`).
4. Parse, don't skim: `.PC5` is ASCII with header / DATA / PROJECT / program files / FORCE / channel sections. Split by program file, preserve rung order/numbers and `SOR…EOR`, build a JSR call tree + MSG index, and resolve addresses inline as `[addr | SYMBOL — description]` or `[addr | NO SYMBOL]` — never invent a symbol. Strip DATA values only when unreferenced *and* zero (referenced set built from all program files plus timer/counter/sequencer operands); always keep each file's defined range, since zero is a valid preset/default.
5. Validate before feeding a model: program-file/data-file counts, MSG count (re-run search from the top — a search pane can hide an MSG on the next rung), chassis/channel match to the Controller Properties record. Feed `INDEX.md` first, then only the chunks a question needs — never raw `.PC5` alone. Decode MSGs from the `DATA` control blocks (`references/pc5-msg-decode.md`, `src/llm/msg_decode.py`) before asking for Setup Screens; one Setup Screen then pins the address extension word for a whole block family.

## Functional Design Spec (FDS)

When asked what a PLC does / who it talks to / an FDS, write `docs/08-functional-design-spec.md` from the parsed chunks, not from memory: dispatcher first (JSR tree from `INDEX.md`), per-file function from rung descriptions + EAS symbols, MSG table from the decoded control blocks, hardware from the IOC/XML. Mark every fact `FILE`/`STATED`/`VERIFIED`/`UNKNOWN` and keep `UNKNOWN` where the export does not prove it (HMI hardware, a file with no JSR into it, command names inferred from one word). An FDS is a baseline for the cutover check, not a commissioning record — acceptance criteria must name the round-trip addresses/sizes and a test lot path.

## Behaviour Report (real-life function)

When asked what the system does in real life, write `docs/10-system-behaviour-report.md` (and a `-he.md` twin when asked in Hebrew — translate prose only, keep every address, file name, and symbol identifier verbatim) from rung descriptions + EAS symbols, not file names: extract all `RUNG DESCRIPTION`/`TITLE` lines per file, group by the state machine each area file implements (step names from B3 flags), and name the physical equipment each rung drives (valves, conveyors, scales). Flag behaviour with no comment or symbol as `INFERRED`, and call out encoding loss (Hebrew rung comments may arrive garbled) as a re-read-in-RSLogix-5 item rather than guessing. One file may hold several copies of one recipe (e.g. VESLA 7/8/9) — describe the recipe once, then the per-copy differences.

## 5/80E Conversion (what changes when the CPU moves)

Write `docs/09-migration-changes.md` from the FDS + MSG map, not from the slogan. Changes are: Controller Properties processor type; Ch. 2 Ethernet (IP/subnet/gateway — reserve, do not reuse a gateway IP that served the old CPU); every MSG re-pointed per `references/pc5-msg-decode.md` (MG blocks: port 1A→2, octal node→IP, re-allocate as even pairs; integer blocks: convert to MG pairs, keeping local destinations); data-file completeness (56 defined vs 35 exported). Unchanged: ladder, JSR tree, local addresses, 1B scanner, I/O wiring. A remote peer must have an Ethernet address (5/80E or bridge) before its MSGs move — one peer at a time.

## Rules & Guardrails
- Never commit secrets, tokens, or `.env` files to git or copy them into Obsidian notes.
- Distinguish observed/verified evidence from assumptions; record exact versions, hashes, timestamps, and downstream checks.
- Do not modify live/production targets without confirming target identity and backup/rollback path in `RUNBOOK.md`.
- Read-only during data collection: observe, photograph, screenshot, copy — no download, edit, force, or mode change.

## Pitfalls & Lessons Learned
- PLC-5/80E (1785-L80E) adds one Ethernet channel (Ch.2) but retains DH+/Remote I/O on 1A/1B — buying it does not remove DH+ from any node. Decide DH+ retention per node (bridge remote I/O first, then remove). Ethernet on PLC-5/E is DF1 over EtherNet/IP messaging, not EtherNet/IP production I/O.
- `.RSP` is the RSLogix 5 / PLC-5 source project; `.RSS` is RSLogix 500 / SLC-500. Renaming between them does not make a file readable in the other editor — open the backup with RSLogix 5 and confirm from the file header/controller info, not the extension alone.
- Identify a bare version string before filing it: `2.57.00.14 CPR9 SR3` is RSLinx Classic, not RSLogix 5 — RSLogix 5's own version is a separate About-screen check. The About box title matters too: RSLogix 5 and RSLogix 500 both shipped 7.10/CPR7, and only RSLogix 5 opens `.RSP`.
- A test/lab PC with nothing configured in RSLinx proves nothing about the line: software presence, driver config, and live node lists are per-PC. Capture RSWho on the factory PC; use a lab PC only for offline backup opens.
- An unmanaged switch has no mgmt IP, VLAN, or port security — segment by physical cable/port only, and record the port per device in the scheme.
- A backup's presence is not a baseline: until a copy opens cleanly in RSLogix 5 and matches the live program name/version, the running program may be the only true copy.
- A file's channel configuration can contradict the stated scope: CONVEYOR.RSP configures DH+ on both 1A (57.6k) and 2A (230.4k) plus a 1B Remote I/O scanner to ASB racks, even though the pilot statement was 'no DH+ needed'. Treat a spoken 'no DH+ needed' as a target, not a fact, until MSG Setup Screens show which channel each MSG/HMI path actually uses.
- Check free memory before proposing growth: CONVEYOR.RSP used 65496 of 65535 words (39 free). A near-full program has no room for added logic on the old CPU; moving to a 5/80E buys headroom, but every new word is then a deliberate decision, not filler.
- An MSG rung is not a destination: the rung shows only the control file and gating contact. Open each MSG's Setup Screen for destination type/path, data type, length, and source/destination addresses — one screenshot per MSG, or the MSG map is incomplete. Dive per MSG in MSG-map order: rung + gating, word-by-word control-block decode, then trace the local destination's bits through the ladder (who writes the remote, who consumes each local bit — e.g. a single polled bit may inhibit a block of outputs). Status-bit numbering differs by block form: integer blocks put EN/ST/DN/ER on bits 15/14/13/12 of word 0, MG blocks on bits 7/6/5/4 of word 0 — converting an integer MSG to an MG pair must remap its gating contact (XIO …/15 → XIO MG…:0/7), not just the destination. In a `.PC5` export the setup is not on the rung at all: it is encoded in the `MG24` data file (one record per MG control), so decode MG24 or re-open the Setup Screens — never read a destination off the ladder line. MG labels are 56-word ELEMENT numbers (`% MG24:1 %` = words 56–111), not word offsets — treating them as offsets overwrites every block with the next; T/C/R/BT labels are word offsets, so only MG/PD/ST need the element stride.
- PC5 section headers are not section-safe: rung comments starting `FORCE:`, `START`, or `DATA` in free text can masquerade as section starts, and `DATA O:277` / `DATA S:127` have no file number before the colon. Parse DATA from the `% LABEL %` word lines (hex `0X` or decimal, 8–10 words per line, base word from the label), treat `CONFIG $4:x` as the channel section, and require a section header to be a whole line (`FORCE` alone) before switching sections — a parser that switches on prefixes truncates program files silently.
- Count mismatches are information, not errors to average away: Controller Properties reports 13 program files / 56 data files, while a Complete Program Save exports 11 `LADDER` sections (files 2–12; 0 is the project name, 1 has no section) and 35 `DATA` sections (defined-but-empty files are omitted). Validate the export against the live counts and explain the difference before quoting either number.
- The first program file is often the dispatcher: in CONVEYOR, File 2's tail JSRs into Files 3–11 in order. Read the dispatcher first and follow the JSR tree; reading files in numeric order without the call tree misses which routines actually run.
- If a version string, station number, or IP is not visible on site, write `UNKNOWN` and where you looked — never estimate it; an invented station/IP propagates silently into the MSG map.
- A scaffold's GitHub link is a claim, not a repo: this project was local-only until the remote was created (from enoch, whose `/usr/bin/gh` holds the auth; aeize3 has SSH only). Verify with `git ls-remote` / the API before promising a URL, and commit docs as they land — an untracked doc is invisible to anyone else.
- A file with no JSR into it is a finding, not a formatting gap: in CONVEYOR, File 12 DRY_PID is never called by any file in the export, so its call mechanism (scanned separately, dead code, or reference) must be resolved before the migration drops or keeps it. Check the JSR tree for every file number, not just the ones called.

## Session Wrap-Up
When finishing substantial work on this project:
1. Update `/home/aeize/Projects/dh-plus-to-eth-plc/HANDOFF.md` with what changed, what is verified, and next steps.
2. Add any new durable rules or gotchas to this `SKILL.md` (put bulky tables/specs in `references/`).
3. Commit and push the docs as they land (`git add -A` covers untracked docs; `artifacts/` is gitignored and regenerates from `src/llm/`), and leave `git status` clean — a doc that only exists locally is invisible to the next instance.
3. Log session outcomes or cross-project findings in Obsidian (`/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md` or `NILIT/02-Logs/`).

## Sub-Projects
- `conveyor` (Conveyor): `subprojects/conveyor/HANDOFF.md` & `references/conveyor.md`
