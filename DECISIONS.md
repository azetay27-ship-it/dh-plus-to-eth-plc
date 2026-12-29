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

---

## ADR-0002: 5/80E is a DH+ + Ethernet CPU, not a DH+ replacement
- **Date:** 2026-12-29
- **Status:** Accepted (pending G2/G3 confirmation of catalog no. per PLC)
- **Context:** User purchased PLC-5/80E processors "to move the data to eth" from a PLC-5/DH+ Poly system. Rockwell 1785-QR001/1785-UM012/1785-IN063B show 1785-L80E has 1 Ethernet channel plus 2 DH+/Remote I/O channels (1A/1B), and Ethernet is DF1 over EtherNet/IP messaging, not EtherNet/IP production I/O.
- **Decision:** Treat Ethernet migration as per-node: swap CPU, re-point MSG/HMI/programming to Ethernet, and decide DH+ retention per node (bridge for remote I/O, then removal). Do not claim DH+ removal, an I/O update-rate change, or a 1:1 swap until inventory (G1–G6) proves it for that PLC.
- **Consequences:** Project needs data/MSG map, ladder baseline, and current/target schemes before any cutover; pilot line first, one dependent line at a time. See `docs/00-MISSION.md` §1, §4–§7.
