# Decisions Log — Conveyor (`dh-plus-to-eth-plc`)

Decisions specific to sub-project `conveyor`.
Project-wide decisions belong in `../../DECISIONS.md`; cross-project decisions belong in Obsidian `NILIT/04-Decisions/`.

---

## conveyor-ADR-001: Initialize sub-project under dh-plus-to-eth-plc
- **Date:** 2026-12-29
- **Status:** Accepted
- **Context:** Track `Conveyor` cleanly inside the parent `dh-plus-to-eth-plc` repository while keeping its own handoff, runbook, docs, and Obsidian hub note.
- **Decision:** Place workspace at `subprojects/conveyor/` and link to Hermes skill reference `hermes/skill/references/conveyor.md` and Obsidian `01-Projects/dh-plus-to-eth-plc/conveyor.md`.

---

## conveyor-ADR-002: Conveyor is the pilot; MSG + HMI only, PLC needs no DH+
- **Date:** 2026-12-29
- **Status:** Accepted (facts `STATED`, unverified on site)
- **Context:** First pilot answers: PLC-to-PLC MSG + HMI data move to Ethernet; field connections stay, conveyor PLC itself needs no DH+ connections; RSLinx/live data/backups on factory PC; switch already up, unmanaged; owner = user, first window in one week (≈2027-01-05, exact TBD), factory manager calls rollback.
- **Decision:** Pilot conveyor only until inventory/MSG/HMI evidence is `VERIFIED`. Target: 5/80E Ethernet (Ch.2) for MSG/HMI; no DH+ retained for the conveyor PLC itself. If verification finds a DH+ dependent (ASB/remote chassis/panel), bridge it via 5/80E Ch.1A/1B instead of forcing removal.
- **Consequences:** Evidence checklist in `../../docs/01-baseline-inventory.md` §6 gates cutover; unmanaged switch means physical port segmentation only.
