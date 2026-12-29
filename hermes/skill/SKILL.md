---
name: dh-plus-to-eth-plc
description: Use when working on Nilit project Migration from DH+ to Ethernet PLC (dh-plus-to-eth-plc).
version: 1.0.0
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
4. `references/` in this skill folder — detailed specs, tables, or protocol notes.
5. `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md` — cross-project links, stakeholders, and historical logs.

## Repo Layout
- `src/` — primary deliverables (code, scripts, configs).
- `docs/` — specs, checklists, diagrams, evidence.
- `ops/` — deployment, backup/restore, operational helpers.
- `artifacts/` — generated outputs/captures (mostly gitignored).
- `hermes/` — this skill (`hermes/skill/`) plus agent briefs and prompt patterns.

## Rules & Guardrails
<!-- Add durable project-specific rules here as you discover them. Keep entries concise and factual. -->
- Never commit secrets, tokens, or `.env` files to git or copy them into Obsidian notes.
- Distinguish observed/verified evidence from assumptions; record exact versions, hashes, timestamps, and downstream checks.
- Do not modify live/production targets without confirming target identity and backup/rollback path in `RUNBOOK.md`.

## Pitfalls & Lessons Learned
<!-- Record non-obvious bugs, environment quirks, and gotchas so future sessions never repeat them. -->
- None recorded yet.

## Session Wrap-Up
When finishing substantial work on this project:
1. Update `/home/aeize/Projects/dh-plus-to-eth-plc/HANDOFF.md` with what changed, what is verified, and next steps.
2. Add any new durable rules or gotchas to this `SKILL.md` (put bulky tables/specs in `references/`).
3. Log session outcomes or cross-project findings in Obsidian (`/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md` or `NILIT/02-Logs/`).


## Sub-Projects
- `conveyor` (Conveyor): `subprojects/conveyor/HANDOFF.md` & `references/conveyor.md`
