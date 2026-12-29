# Decisions Log — Migration from DH+ to Ethernet PLC

Lightweight project-local Architecture & Operational Decision Records (ADRs).
For decisions affecting multiple Nilit projects, create a note in Obsidian `NILIT/04-Decisions/` and link it here.

---

## ADR-0001: Initialize project with Nilit universal workflow template
- **Date:** 2026-12-29
- **Status:** Accepted
- **Context:** Need consistent structure across local files, GitHub, Obsidian brain, and Hermes agents regardless of project domain.
- **Decision:** Use the domain-agnostic Nilit workflow layout (`docs/`, `src/`, `ops/`, `artifacts/`, `hermes/`, `.github/`) linked to Obsidian `/home/aeize/Obsidian/NILIT/01-Projects/dh-plus-to-eth-plc.md`.
- **Consequences:** Uniform navigation and handoff discipline across all Nilit projects; unused folders can remain empty or be removed if not needed.
