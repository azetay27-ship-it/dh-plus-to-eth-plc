# AGENTS.md — Migration from DH+ to Ethernet PLC

Instructions for any AI agent (Hermes, Codex, Antigravity, etc.) working on `dh-plus-to-eth-plc`.

## 1. Mandatory Reading Order
Before making changes or giving operational advice, read:
1. `HANDOFF.md` — current verified truth, open work, and blockers.
2. `RUNBOOK.md` — how to build, run, verify, and safely roll back.
3. `DECISIONS.md` — settled choices so you do not relitigate or break them.
4. `hermes/skill/SKILL.md` — distilled project rules, pitfalls, and reference pointers.
5. Obsidian Brain Hub (when cross-project context or history is needed): `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`

## 2. Project Identity
- **Slug:** `dh-plus-to-eth-plc`
- **Local Path:** `/home/aeize/Projects/dh-plus-to-eth-plc`
- **GitHub Remote:** `git@github.com:azetay27-ship-it/dh-plus-to-eth-plc.git`
- **Obsidian Note:** `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`
- **Hermes Skill:** `dh-plus-to-eth-plc`

## 3. Core Working Rules
- **Verify facts, don't assume:** Distinguish observed/tested evidence from hypotheses. Record versions, timestamps, and concrete outputs.
- **No silent destructive actions:** Never run irreversible or production-impacting changes without explicit confirmation and a documented rollback path in `RUNBOOK.md`.
- **Secrets hygiene:** Never commit credentials, tokens, private keys, or `.env` files to git or copy them into Obsidian notes. Reference secret names/vault locations only.
- **Keep surfaces in sync:**
  - Code, configs, specs, runbooks → this git repository.
  - Reusable agent gotchas & operational rules → `hermes/skill/SKILL.md`.
  - Session logs, cross-project context, people/system links → Obsidian Brain (`/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`).
- **Update `HANDOFF.md` before ending a meaningful session** so the next agent or human can resume immediately.

## 4. Project-Specific Guardrails
<!-- Add hard constraints specific to this project (runtime versions, off-limits targets, safety locks, etc.) -->
- None recorded yet — add them here as soon as discovered.

## 5. Verification Checklist Before Reporting "Done"
- [ ] Changes verified with concrete evidence (command output, hash, test, or inspection).
- [ ] `HANDOFF.md` updated if state, blockers, or next steps changed.
- [ ] `DECISIONS.md` updated if a non-trivial choice was made.
- [ ] `hermes/skill/SKILL.md` updated if a durable rule/pitfall was learned.
- [ ] `git status` checked — no stray temp files or secrets staged.
