# 11 — RSLinx Configuration: Conveyor on a 5/80E (Ch. 2 Ethernet)

> Status: **design only, 2026-12-29.** Nothing in RSLinx has been
> changed on the factory PC yet — its live driver list is still
> `UNKNOWN` (the lab/test PC's RSLinx is empty and proves nothing
> about it). Baseline: `docs/07-msg-map.md`, conversion rules
> `docs/09-migration-changes.md` §4 + skill
> `references/pc5-msg-decode.md`. All facts below are `FILE` /
> `STATED` / `PROPOSED` as marked; do not treat a `PROPOSED` driver
> name or IP as assigned until it is written on the bench copy.
>
> Prerequisite, in RSLogix 5 (offline copy only): processor changed
> to 5/80E and **Ch. 2 configured with an IP address, subnet mask,
> and gateway** (`docs/09` §2–§3). RSLinx cannot browse a CPU that
> has no Ch. 2 address yet. Inside RSLogix 5 there is otherwise
> nothing new to write: the ladder, JSR tree, local addresses, and
> 1B scanner stay as-is — only MSG control blocks move (see §1).

## 1. The pivot: MG24:1 → MG24:0 on Ethernet

First MSG moved, and the template for the other nine. MG24
elements are 56-word blocks; an Ethernet MSG occupies **two
consecutive elements** (1st = message, 2nd = destination address),
starting on an **even** element.

| | Before (`FILE`) | After (`PROPOSED`) |
| --- | --- | --- |
| Rung | File 9, Rung 94 | File 9, Rung 94 — rung unchanged |
| Control | `MG24:1` (words 56–111, one DH+ element) | `MG24:0` (words 0–55 message + 56–111 destination-address element) |
| Transport | Port **1A** (DH+, 57.6k), station **027** octal (stored dec 23) | Port **2** (Ethernet), destination = **IP address** of the COMTEA peer (`UNKNOWN` until that peer has a 5/80E or DH+→Ethernet bridge) |
| Command | Typed Read, 9 elements | Typed Read, 9 elements — unchanged |
| Addresses | Local `N10:401` ← remote `N11:301` | Local `N10:401` ← remote `N11:301` — unchanged |
| Gating | `XIC T4:191/DN` | `XIC T4:191/DN` — unchanged. This MSG has **no** `/15` contact, so the integer→MG status-bit remap (`/15` → MG word 0 bit 7) does **not** apply here; it applies only to the four converted integer blocks in §2. |
| Status bits | MG word 0: EN/ST/DN/ER on bits 7/6/5/4 | Same bits, now in word 0 of element 0 |

Procedure in RSLogix 5:

1. On a **new project from the working `.RSP` copy** (never the
   baseline), re-enter the MSG at control `MG24:0`: Destination
   Type = Ethernet, Port = 2, Destination Address = COMTEA peer IP,
   same data type/length/source/destination as the Setup Screen.
2. Do **not** edit the old `MG24:1` block in place and do not
   re-point the rung at a word offset — `MG24:0` is an *element*,
   i.e. words 0–55; the rung's MSG operand becomes `MG24:0`.
3. Bench-download (§4) and confirm `.DN` with `.ERR = 0` and the
   same `N10:401` values as the /60 run before touching MSG #2.
   One peer at a time: if COMTEA has no Ethernet address yet, this
   MSG stays on 1A and the pivot is the first thing to revisit.

## 2. Proposed re-allocation of all 10 MSGs (MG24, 21 elements)

`PROPOSED` order = MSG-map order (`docs/07` #1–#10 is not used;
MG messages first, then the integer conversions, so the first
pilot pair is 0/1). MG24 has 21 elements (0–20); this fills 0–19
and leaves element 20 spare. Confirm against the Data Files list
before downloading — if a decision changes the order, re-enter
again; never swap two pairs by editing one block.

| New pair (even/odd) | Old control | MSG | Size | Local ←/→ remote |
| --- | --- | --- | --- | --- |
| `MG24:0` / `1` | `MG24:1` | Typed Read, station 027 (COMTEA) | 9 | `N10:401` ← `N11:301` |
| `MG24:2` / `3` | `MG24:2` | Typed Write, station 027 (COMTEA) | 11 | `N10:451` → `N11:351` |
| `MG24:4` / `5` | `MG24:4` | Typed Read, station 05 (Poly) | 4 | `N7:430` ← file `13:566` |
| `MG24:6` / `7` | `MG24:5` | Typed Read, station 05 (Poly) | 4 | `N7:420` ← `N7:654` |
| `MG24:8` / `9` | `MG24:6` | Typed Read, station 05 (Poly) | 4 | `N7:424` ← `N7:205` |
| `MG24:10` / `11` | `MG24:10` | Typed Read, station 011 | 1 | `B3:200/4` ← `B3:105/0` |
| `MG24:12` / `13` | `N12:220` | Typed Read, station 7 | 1 | `N12:230` ← `B3:18` (gate: `XIO N12:220/15` → `XIO MG24:12/7`) |
| `MG24:14` / `15` | `N12:231` | Typed Read, station 7 | 1 | `N12:240` ← `N7:0` (gate → `XIO MG24:14/7`) |
| `MG24:16` / `17` | `N12:341` | PLC-3 style, station 7 | 40 | `N12:350` ← file `34:181` (gate → `XIO MG24:16/7`; command becomes PLC-5 Typed Read only if station 7 is itself a 5/80E) |
| `MG24:18` / `19` | `N12:351` | PLC-3 style, station 7, was **2A** | 7 | `N12:362` ← file `12:390` (gate → `XIO MG24:18/7`; only user of 2A — moving it frees 2A) |

Local destinations stay exactly as listed; the freed
`N12:220–361` words are left unused. Commands, sizes, addresses,
and gating timers stay — only transport (port, destination
encoding, control-block address) changes.

## 3. RSLinx Classic configuration (factory PC)

Sources: RSLinx Classic Help, *EtherNet/IP driver configuration*
(driver applies to PLC-5 / SLC 5 / ControlLogix); 1785-UM012
*Configuring Channel 2 for Ethernet Communication* (IP assigned
in programming software or via BOOTP; each controller needs a
unique IP). Version `STATED`: RSLinx Classic 2.57.00.14 CPR9 SR3
— confirmed on the **lab** PC; re-confirm on the factory PC.

### 3.1 Capture before changing anything

1. Factory PC, RSLinx Classic: screenshot `Communications >
   Configure Drivers` (every driver name/type) and RSWho
   (driver → node tree). Record names verbatim — existing
   driver names are `UNKNOWN` here, and the file's last session
   used `AB_ETH-1` through a gateway node (`192.168.250.50`,
   `docs/04` §2), which is **not** the new CPU.
2. `ipconfig /all` on the factory PC; note its adapter IP,
   subnet, and gateway. The 5/80E's reserved IP must be on
   the same subnet as the adapter RSLinx will use.
3. File both under `artifacts/evidence/` as
   `YYYY-MM-DD_<ID>_<type>.<ext>` before adding any driver.

### 3.2 Driver set after migration (transition state)

| Driver (name `PROPOSED` unless noted) | Type | Serves | Lifetime |
| --- | --- | --- | --- |
| `AB_ETHIP-1` | **EtherNet/IP** | 5/80E Ch. 2 (programming, online, MSG transport is in the CPU, not RSLinx) | Permanent |
| Existing DH+ driver (name `UNKNOWN` — capture in §3.1) | DH+ | Ch. 1A (57.6k, node 2) and Ch. 2A (230.4k, node 2) until their last MSGs move | Remove 2A leg after `N12:351` → `MG24:18`; remove driver only after all 10 MSGs are on Ethernet and acceptance is signed |
| DF1 driver | DF1 | Ch. 0 point-to-point only, if used at all | Optional — no MSG uses Ch. 0 |
| `AB_ETH-1` (legacy, from `docs/04`) | Ethernet device | Old gateway at `192.168.250.50` reaching the /60 | Retire when the /60 is off the line; do **not** reuse its name for the new driver until then, and do not reuse `192.168.250.50` as the 5/80E's IP until the gateway's role is confirmed |

Do not add a second EtherNet/IP driver for the same adapter
unless a second subnet/adapter appears; on a multihomed PC,
select the adapter/IP actually in use in the driver dialog.

### 3.3 Add the EtherNet/IP driver (bench first, then factory PC)

1. Bench: assign the 5/80E Ch. 2 IP in RSLogix 5 (Controller
   Properties → Channel 2 / Ethernet) and download to the bench
   CPU. (BOOTP is an alternative assignment method per
   1785-UM012, but programming-software assignment keeps the
   address in the `.RSP` — preferred here.)
2. On the PC (bench PC, then factory PC): RSLinx Classic →
   `Communications > Configure Drivers` → select **EtherNet/IP**
   from *Available Driver Types* → `Add New` → name it
   `AB_ETHIP-1` → OK.
3. In the driver configuration dialog, select the local network
   adapter / IP that is on the 5/80E's subnet. Ensure the
   adapter's subnet/gateway match the CPU's Ch. 2 settings and
   that nothing blocks EtherNet/IP (UDP/TCP **44818**).
4. `Browse` / add the device: the 5/80E should appear as an
   Allen-Bradley PLC-5 on its Ch. 2 IP. Add it to the driver.
   A red-X / unrecognised device means IP, subnet, or Ch. 2
   download — not the ladder — is wrong; fix that first.
5. RSWho: verify the tree shows the new driver → PLC-5 node,
   and RSLogix 5 goes online through it (Controller Properties
   → Driver/Route show the EtherNet/IP path, not `TCP-2` /
   `192.168.250.50`).

### 3.4 What RSLinx does and does not do here

- RSLinx is the **programming / online / data** path only:
  RSLogix 5 downloads, RSWho, and any HMI/DDE-OPC reads that
  still go through a Linx node. It is not an EtherNet/IP
  production-I/O scanner — PLC-5/E messaging is DF1 over
  EtherNet/IP (port 2), per `docs/09` §3.
- PLC-to-PLC MSGs are CPU-to-CPU on port 2 once re-entered;
  they do not pass through RSLinx. Do not "fix" a failed MSG
  by changing RSLinx first — check the peer's Ch. 2 IP and the
  MSG's `.ERR` / `.RLEN` / `.DLEN` in the MG block.
- HMI vendor/model/comms path are still `UNKNOWN`
  (`docs/01` §5); re-point the HMI in Phase 5 only after the
  5/80E is online via `AB_ETHIP-1`. Do not delete the DH+ driver
  until the HMI's last DH+ read/write is proven on Ethernet.

## 4. Verification before the window

1. Bench 5/80E: RSWho shows the PLC-5 via `AB_ETHIP-1`;
   RSLogix 5 online, program match, free memory recorded
   (expected ~35K words on the 100K CPU).
2. `MG24:0` (the pivot): `.DN` set, `.ERR = 0`, `N10:401`
   matches the /60 run for the same COMTEA state. Then the
   remaining pairs in §2 order, one peer at a time.
3. All 10 MSGs `.DN`, `.ERR = 0`; scan time recorded; test lot
   advances 4.11 → 4.14 → dryer → VESLA (`docs/09` §6).
4. Rollback: old /60 + baseline `.RSP` (sha256
   `03bd53f3…936d6`) restorable inside the window budget;
   factory manager calls rollback.

## 5. Open UNKNOWNs gating this config

- Factory-PC RSLinx version and existing driver names / RSWho
  node list (§3.1 — capture first).
- Subnet, gateway, and the reserved 5/80E Ch. 2 IP; whether
  `192.168.250.50` is free or still the gateway's address.
- Peer Ethernet addresses: COMTEA (027), Poly (05), station
  011, station 7 — each needs a 5/80E or bridge before its
  MSGs move; a peer without one keeps its MSGs on 1A/2A.
- HMI vendor/model and its current comms path.
- Whether `MG24:0`'s COMTEA peer is Ethernet-ready at bench
  time; if not, bench-verify the pair with a second 5/80E
  acting as COMTEA, or defer the pivot's live proof.