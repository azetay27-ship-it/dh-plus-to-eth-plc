# 04 — CONVEYOR.RSP Open Findings (from file, offline)

> Evidence: screenshots taken 2026-12-29 11:02–11:05, RSLogix 5 Pro
> 7.10.00 CPR7, test PC, opening working copy
> `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.RSP`
> (sha256 `03bd53f3a43d338749961a847d370171ea9fcd97fae78e688b37e15757e936d6`,
> last saved in file 2026-09-12). All facts below are `FILE` — read from
> the saved project, not from the live PLC. Physical / RSLinx confirmation
> is still pending. Processor Mode in file: OFFLINE.
> Last updated: 2026-12-29

## 1. Controller Properties — General tab

Screenshot: `2026-12-29 11_02_34-Controller Properties.png`

| Field | Value (exactly as shown) |
| --- | --- |
| Platform | Enhanced |
| Processor | PLC5/60 |
| Series | A |
| Memory | 65535 |
| DH+/RIO Comm Plug #1 Series/Rev | A/G |
| DH+/RIO Comm Plug #2 Series/Rev | A/G |
| Processor Name | CONVEYOR |
| Revision | F |
| Program Files | 13 — 54785 Words |
| Overhead | 414 |
| Data Files | 56 — 10297 Words |
| Memory Used | 65496 Words |
| Free Memory | **39 Words** |
| Last Edit TimeStamp | 9/12/2026 14:15:47 |
| Processor Mode | OFFLINE |
| Program Checksum | 0000 |
| Ignore Edit TimeStamp for Online File Match | unchecked |

**Implication:** the program is essentially full on a PLC-5/60
(54785 + 10297 + 414 = 65496 of 65535). There is no room to grow on
this CPU. A 5/80E (100K words) gives headroom, but the migration must
not add data/logic casually — every new word is a decision.

## 2. Controller Communications tab

Screenshot: `2026-12-29 11_03_10-Controller Properties.png`

| Field | Value |
| --- | --- |
| Driver | TCP-2 |
| Route | CIP Path 1.2.2 to link 0 |
| Processor Node | 2 (shown as "Octal [=2 Decimal]") |
| Last Configured (System) | AB_ETH-1 — Node 14o — CIP Path 16.15.49.57.50.46.49.54.56.4… (screenshot truncated at right edge) |
| Reply Timeout | 10 Sec. |
| Single Threading for Up/DnLoads | unchecked |
| Comms Path | `IL-0662!TCP-2\192.168.250.50\Backplane\2\CH A\2` |

**Implication:** the last online session reached this PLC-5/60 through
an Ethernet node at **192.168.250.50** (a gateway/Linx node — the
/60 itself has no Ethernet port). Reserve/check that IP before
planning the 5/80E's own Ethernet address; do not assume it is free.
Processor Node "2" here is the comms node for the last session, not
necessarily the DH+ station — see §3.

## 3. Channel properties (Edit Channel Properties)

Screenshots: `2026-12-29 11_04_26` through `11_04_45` (one per tab).

| Channel | Mode / type | Settings |
| --- | --- | --- |
| **Ch. 0** | System (Point-To-Point); Remote Mode Change Enable, Attention Char 0x1b, System `S`, User `U`; Diagnostic File 51 | Serial Port: Baud 19.2K, Parity None, 8 bits/char, Stop Bits 1, Error Detect BCC, Control Line No Handshaking |
| **Ch. 1A** | Data Highway Plus (DH+) | Diagnostic File 52; Baud **57.6 kBaud**; Node Address **2**; Link ID 0; Global Status Flags File 53 |
| **Ch. 1B** | Remote I/O Scanner | Diagnostic File 23; Baud **230.4 kBaud**; racks configured FULL: 12 (120-127), 13 (130-137), 14 (140-147), 15 (150-157), 20 (200-207), 2 (020-027), 3 (030-037); Fault/Inhibit/Reset 0 |
| **Ch. 2A** | Data Highway Plus (DH+) | Diagnostic File 54; Baud **230.4 kBaud**; Node Address **2**; Link ID 0; Global Status Flags File 55 |
| **Ch. 2B** | Inactive | — |

**Implication — this revises the pilot assumption:** the file configures
DH+ on **two** channels (1A at 57.6k and 2A at 230.4k, both Node 2,
Link 0) and a 1B Remote I/O scanner network. "The PLC itself doesn't
need DH+ connections" is therefore a *target* statement, not a file
fact — moving MSG/HMI off DH+ does not by itself remove either DH+
channel or the scanner network. What 2A's DH+ link actually serves
(MSG destinations? HMI? another PLC?) is still unknown — see §5.

## 4. I/O Configuration — Chassis Table

Screenshot: `2026-12-29 11_03_53-...-[I_O Configuration - Chassis Table].png`

| Chassis | I/O Channel | Chassis Type | Adapter | Rack Addressing | Rack | Group | Span | Complementary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chassis_1 | Local | 1771-A1B (4 slots) | PLC-5/60 | 1 Slot | 0 | 0 | 0/0–0/3 | -- |
| Chassis_2 | 1B · <I/O Scanner> | 1771-A4B (16 slots) | 1771-ASB Series B | 1 Slot | 12 | 0 | 12/0–13/7 | NO |
| Chassis_4 | 1B · <I/O Scanner> | 1771-A4B (16 slots) | 1771-ASB Series B | 1 Slot | 14 | 0 | 14/0–15/7 | NO |
| Chassis_6 | 1B · <I/O Scanner> | 1771-A2B (8 slots) | 1771-ASB Series B | 1 Slot | 20 | 0 | 20/0–20/7 | NO |
| Chassis_7 | 1B · <I/O Scanner> | 1771-A4B (16 slots) | 1771-ASB Series B | 1 Slot | 2 | 0 | 2/0–3/7 | NO |

Channel annotations in table: `0 · <DF1>`, `1A · <DH+>`,
`2A · <DH+>`, `2B · <unused>`. No complementary I/O anywhere.

**Implication:** four remote racks are scanned via **1771-ASB Series B**
adapters on channel 1B. The chassis table shows *no modules in slots*
for the local or remote racks in this screenshot — module-level
inventory (1771-IB/OQ etc. per slot) is still missing; the file's
slot detail must be captured separately (or the screenshot was taken
with slot detail collapsed). Confirm physical racks 12, 14, 20, 2
exist and match.

## 5. LAD 6 — MSG evidence (partial)

Screenshot: `2026-12-29 11_05_48-...-[LAD 6 - 4_14_4_16].png`

Search Results pane listed (visible portion):
- MSG in File 8, Rung 2
- MSG in File 9, Rung 94
- MSG in File 9, Rung 97
- MSG in File 10, Rung 64
- MSG in File 10, Rung 67
- MSG in File 10, Rung 179
- MSG in File 6, Rung 146

Rungs visible in LAD 6:
- **0146:** contact `N12:220/15`, then MSG Read/Write Message,
  Control `N12:220`, Setup Screen (parameters not expanded).
- **0147:** contact `N12:231/15`, then MSG Read/Write Message,
  Control `N12:231`, Setup Screen (parameters not expanded).
  (Rung 0147 does not appear in the visible Search Results list —
  re-run the MSG search from the top of the program; the count is
  at least 8 MSGs, not 7.)
- **0148–0151:** highlighted/commented rungs (`4.14.1-dry1…dry4`):
  contacts `B3:43/13`, `B3:43/14`, `B3:43/15`, `B3:44/0` driving
  latching outputs `B3:43` (bits 13/14/15) and `B3:44` (bit 0) —
  likely MSG-status handling, but the contact types and the link to
  the two MSGs above are not yet confirmed from this screenshot.

**Missing — next evidence, in order:**
1. Open the **Setup Screen** of each MSG (0146, 0147, then the six
   other files/rungs): destination type (DH+/Ethernet), node/path,
   data type, length, source/destination addresses. One screenshot
   per Setup Screen.
2. Re-run the MSG search from the top and capture the complete
   Search Results list (scroll to the end).
3. Slot-level module detail from I/O Configuration (per chassis).
4. Data Files sizes/free space (B3, N7, F8, S2, T4, C5).
5. Physical confirmation: PLC-5/60 plate, racks 12/14/20/2, DH+
   stations on 1A and 2A (both Node 2 in file — verify SW1).

## 6. What changed vs earlier assumptions

| Earlier | Now (from file) |
| --- | --- |
| PLC model unknown | PLC-5/60, Series A, Revision F (FILE) |
| "No DH+ needed by PLC itself" | File has DH+ on 1A (57.6k, node 2) **and** 2A (230.4k, node 2), plus 1B scanner to 4 ASB racks |
| Ethernet was the new thing | Last session already used Ethernet via gateway 192.168.250.50 (TCP-2 / AB_ETH-1) — /60 has no Ethernet port of its own |
| Room to grow | 39 words free of 65535 — essentially full |
| Backup file format | `.RSP` RSLogix 5 project, created by revision 7.10.00.11 |

Nothing here is `VERIFIED` against the live line yet. Do not design
the 5/80E cutover from this file alone.