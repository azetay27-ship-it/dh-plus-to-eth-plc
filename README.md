# Migration from DH+ to Ethernet PLC

> Migrate plant PLC communications from legacy Data Highway Plus (DH+) to Ethernet.

## Surfaces & Links
- **Local Repo:** `/home/aeize/Projects/dh-plus-to-eth-plc`
- **GitHub:** `https://github.com/azetay27-ship-it/dh-plus-to-eth-plc` (`git@github.com:azetay27-ship-it/dh-plus-to-eth-plc.git`)
- **Obsidian Brain Hub:** `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`
- **Hermes Skill:** `hermes/skill/SKILL.md` (linked at `~/.hermes/skills/dh-plus-to-eth-plc`)

## Start Here (Reading Order)
1. [HANDOFF.md](HANDOFF.md) — Current verified state, blockers, and exact next steps.
2. [AGENTS.md](AGENTS.md) — Working rules, guardrails, and agent conventions.
3. [RUNBOOK.md](RUNBOOK.md) — Setup, execution, verification, and recovery procedures.
4. [DECISIONS.md](DECISIONS.md) — Key design and operational decisions.

## Repository Layout
```text
dh-plus-to-eth-plc/
├── README.md           # Overview and navigation
├── AGENTS.md           # Instructions and guardrails for AI agents
├── HANDOFF.md          # Authoritative current state & next steps
├── DECISIONS.md        # Project-local decision log (ADRs)
├── RUNBOOK.md          # Setup, operation, verification, rollback
├── TODO.md             # Milestones and task checklist
├── CHANGELOG.md        # Notable changes by date/version
├── docs/               # Specs, diagrams, checklists, notes
├── src/                # Primary project deliverables (code, scripts, configs)
├── ops/                # Deployment, provisioning, operational helpers
├── artifacts/          # Build outputs, captures, exports (mostly gitignored)
├── hermes/             # Project-scoped Hermes skill, briefs, and prompt patterns
└── .github/            # GitHub issue/PR templates and CI workflows
```

## Quick Start
<!-- Adapt to whatever this project actually is (code, hardware, ops, research, etc.) -->
1. Check prerequisites in [RUNBOOK.md](RUNBOOK.md).
2. Copy `.env.example` to `.env` if local config variables are needed (never commit `.env`).
3. Follow the verification step in [RUNBOOK.md](RUNBOOK.md).


## Sub-Projects
- **Conveyor** — [`subprojects/conveyor/`](subprojects/conveyor/README.md): Conveyor PLC migration from DH+ to Ethernet.
