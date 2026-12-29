# 09 — Changes Required: CONVEYOR on a PLC-5/80E (1785-L80E)

> Baseline: `docs/08-functional-design-spec.md` (PLC-5/60,
> Series A / Rev F, 65,496 of 65,535 words used).
> Target: 1785-L80E, 100K words, 1 Ethernet (Ch. 2) +
> 2 DH+/RIO channels (1A/1B) — ADR-0002.
> Sources: 1785-RM001 Ch. 16 (MSG control blocks / Ethernet
> MSGs), 1785-UM022 (MG layout), 1785-QR001 (5/80E limits).
> All changes below are `FILE`-grounded unless marked
> `UNKNOWN`. Nothing here authorises a download until the
> bench test in §6 passes.

## 1. What does NOT change

- Ladder logic: all 11 files, rung order, JSR tree
  (File 2 → Files 3–11, rungs 414–422), timers, counters,
  PID loops, and every local address (B3, N7, N9–N12,
  T4, F8) stay byte-identical.
- I/O: local rack 0 (empty) and the four ASB racks
  (12, 14, 20, 2) scanned over 1B Remote I/O — same
  spans, same modules, same wiring.
- MSG semantics: command types, sizes, local/remote
  addresses, and gating timers — only the transport
  (channel, destination encoding) changes.
- Program name `CONVEYOR`, DH+ node 2 (while 1A/2A are
  retained), and the `.RSP` baseline (sha256
  `03bd53f3…936d6`) as the rollback source.

## 2. Controller identity (RSLogix 5, offline copy)

1. Open a **new** project from the working `.RSP` copy —
   never overwrite the baseline. Change Controller
   Properties → Processor to **5/80E** (1785-L80E);
   confirm the physical plate's Series/Revision when
   the CPU arrives (`UNKNOWN` until then).
2. Memory ceiling becomes 100K words; the current
   65,496-word program fits with ~35K words of headroom.
   Record actual free memory after download.
3. Keep Processor Name `CONVEYOR`; re-check the comms
   path — the old `192.168.250.50` was a gateway for a
   CPU with no Ethernet port, not the new CPU's address.

## 3. Channels

| Channel | Before (PLC-5/60) | After (5/80E) |
| --- | --- | --- |
| 0 | DF1 Point-to-Point, 19.2K | Keep, or leave DF1 — optional; no MSG uses it |
| 1A | DH+, 57.6k, node 2 | **Retain initially** (9 MSGs still on it); remove only after all 9 move to Ethernet |
| 1B | Remote I/O scanner, 230.4k, racks 12/14/20/2 | **Identical** — the 5/80E's 1B channel is the scanner's new home |
| 2A | DH+, 230.4k, node 2 | **Retain until N12:351 moves**, then free (its only user) |
| 2B | Inactive | Inactive |
| 2 (Ethernet) | — (no such port) | **New: configure IP address, subnet, gateway.** Reserve one free IP per 5/80E; do not reuse 192.168.250.50 until its gateway role is confirmed |

## 4. MSG instructions — the real work

### 4.1 The six MG blocks (MG24:1, 2, 4, 5, 6, 10)

Ethernet MSGs on a 5/80E (1785-RM001 §16-6):

- Port number **2**; destination becomes a full **IP
  address** instead of a DH+ octal node.
- The control block is the **MG file**, using **two
  consecutive elements** (first = message, second =
  destination address), starting on an **even** element.
  Current singles (MG24:1, 2, 4, 5, 6, 10) must be
  re-allocated as even pairs, e.g. 0/1, 2/3, 4/5, 6/7,
  8/9, 10/11. MG24 has 21 elements (0–20) — enough.
- Each MSG must be **re-entered** (new control-block
  address); the rung gating (T4:191/192/150/255/256/295)
  and the ladder around it do not change.
- Command, size, and local/remote addresses stay:
  MG24:1 Typed Read 9 (N10:401 ← N11:301, station 027),
  MG24:2 Typed Write 11 (N10:451 → N11:351),
  MG24:4 Read 4 (N7:430 ← file 13:566, station 05),
  MG24:5 Read 4 (N7:420 ← N7:654, station 05),
  MG24:6 Read 4 (N7:424 ← N7:205, station 05),
  MG24:10 Read 1 (B3:200/4 ← B3:105/0, station 011).

### 4.2 The four integer blocks (N12:220, 231, 341, 351)

Integer control blocks are **DH+ (1A) only** — the
Ethernet screen never appears for them. Convert each
to an MG pair as in §4.1:

| Old | Size | Remote | New MG pair | Command after conversion |
| --- | --- | --- | --- | --- |
| N12:220 → local N12:230 | 1 | B3:18, station 7 | even MG pair | PLC-5 Typed Read (unchanged) |
| N12:231 → local N12:240 | 1 | N7:0, station 7 | even MG pair | PLC-5 Typed Read (unchanged) |
| N12:341 → local N12:350 | 40 | file 34:181, station 7 | even MG pair | PLC-3 Word Range Read — or PLC-5 Typed Read **if** the station-7 device is itself converted to a 5/80E |
| N12:351 → local N12:362 | 7 | file 12:390, station 7 | even MG pair | PLC-3 Word Range Read — or PLC-5 Typed Read if station 7 is converted |

Local destinations (N12:230/240/350/362) must stay
unless every ladder reference to them is updated —
prefer keeping them; the freed N12:220–361 control
words are then simply unused.

### 4.3 The peer problem (the change nobody sees in the file)

Every MSG above assumes the **remote** end also speaks
Ethernet. If only the conveyor CPU moves first:

- Stations 027 (COMTEA), 05 (Poly), 011, and 7 must
  each have a 5/80E (or a DH+→Ethernet bridge, e.g.
  1785-ENET) with an IP before their MSGs can move —
  otherwise keep those MSGs on 1A/2A DH+ and move
  them one peer at a time.
- The MMI/HMI (vendor `UNKNOWN`) must be re-pointed
  from DH+/serial to the new Ethernet IP; capture
  this in Phase 5 before cutover.

## 5. Data files

- Define all **56** data files on the 5/80E (the
  export shows 35 `DATA` sections; the other 21 are
  defined-but-empty — confirm against the Data Files
  list, §10 of the FDS).
- Keep MG24's size (21 elements); re-allocate the
  pairs per §4.1. Keep N12:220–361 free.
- Preserve T4 .PRE values, F8 float initial values,
  and BT13 control blocks verbatim.

## 6. Verification before the window

1. Bench download to the 5/80E on the test PC (offline
   first, then live with the scanner racks disconnected
   or in REM).
2. All 10 MSGs show .DN with .ERR = 0 and the same
   local values as the /60 run; scan time recorded.
3. Test lot advances 4.11 → 4.14 → dryer → VESLA;
   alarms present on the MMI; File 12 PID loops run
   (call mechanism resolved first — §5.1 of the FDS).
4. Rollback drill: old /60 + `.RSP` restored in the
   window time budget; factory manager calls it.

## 7. Order of work

1. Resolve File 12's call mechanism and the station-7
   device type (one ladder read + one screen each).
2. Reserve the 5/80E's IP; create the new project
   from the baseline copy.
3. Controller Properties + channels (§2–3).
4. MSG conversions (§4), one peer at a time.
5. Bench test (§6), then the downtime window.