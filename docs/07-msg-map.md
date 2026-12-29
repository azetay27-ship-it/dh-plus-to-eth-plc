# 07 — MSG Map (decoded from CONVEYOR.PC5 DATA, 2026-12-29)

> Method: rung `SOR ... MSG <control> ... EOR` → control block
> address → `DATA` section lookup. Reproduce with
> `python3 src/llm/msg_decode.py "CONVEYOR.PC5"`.
> Sources: 1785-RM005 / 1785-UM022 MG layout (56-word elements:
> w0 status, w1 .ERR, w2 .RLEN, w3 .DLEN, w4 modifiers,
> w6 port ID, w7 command/pushwheel, w8 station, w14.. local
> address, w24.. remote address); 1785-RM001 Ch.16 integer
> blocks (11–15 words by command). All values below are `FILE`
> (from the saved export, not a live PLC).

## 1. The 10 MSGs

| # | File / Rung | Control | Type | RLEN | Channel | Station (stored dec / DH+ octal) | Gating (from rung) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 / 146 | N12:220 | integer | 1 | 1A (w3 hi 04) | 7 / 7 | XIO N12:220/15 |
| 2 | 6 / 147 | N12:231 | integer | 1 | 1A (w3 hi 04) | 7 / 7 | XIO N12:231/15 |
| 3 | 6 / 295 | MG24:10 | MG | 1 | 1A (w6 0x1000) | 9 / 011 | XIC T4:295/DN |
| 4 | 8 / 1 | N12:341 | integer | 40 | 1A (w3 hi 04) | 7 / 7 | XIO N12:341/15 |
| 5 | 8 / 2 | N12:351 | integer | 7 | 2A (w3 hi 06) | 7 / 7 | XIO N12:351/15 |
| 6 | 9 / 94 | MG24:1 | MG | 9 | 1A (w6 0x1000) | 23 / 027 | XIC T4:191/DN |
| 7 | 9 / 97 | MG24:2 | MG | 11 | 1A (w6 0x1000) | 23 / 027 | XIC T4:192/DN |
| 8 | 10 / 64 | MG24:5 | MG | 4 | 1A (w6 0x1000) | 5 / 05 | AFI + XIC T4:255/DN |
| 9 | 10 / 67 | MG24:4 | MG | 4 | 1A (w6 0x1000) | 5 / 05 | AFI + XIC T4:256/DN |
| 10 | 10 / 179 | MG24:6 | MG | 4 | 1A (w6 0x1000) | 5 / 05 | XIC T4:150/DN |

MG command decode is consistent across all six: modifiers
w4=16 + command w7=0x0F68 = read; w4=18 + w7=0x0F67 = write
(only MG24:2, "WRITE TO COMTEA"). EAS names MG24:1 "READ FROM
COMTEA", MG24:2 "WRITE TO COMTEA", MG24:4/5 "Poly Read" —
MG24:6 (no EAS name) and MG24:10 share the read signature.

**Channel consequence:** all six MG messages are on port 1A
(57.6k, node 2). Of the four integer messages, three decode
to 1A and N12:351 to 2A (230.4k) — so **2A is used by exactly
one MSG** (File 8 Rung 2). If that one message moves to
Ethernet, 2A becomes free; 1A cannot die until all six MG
messages + three integer messages move. This is the decision
the 2A trunk walk must confirm physically.

## 2. Decoded addresses (confirmed against Setup Screen + EAS)

Address segment format, now confirmed by the MG24:1 Setup
Screen (N10:401 local, N11:301 remote, 9 elements):
`0x0700` header, then `(file << 8) | 0xFF` + a byte-swapped
element word (`element = (lo_byte << 8) | hi_byte`), then a
`0x04xx` terminator (low byte 4 local / 0 remote). Short form
for single-element / bit addresses: `(file << 8) | element-byte`
followed by `(type << 8) | sub` (hi 03 = bit, 04 = word).

| MSG | Direction | Local address | Remote address | Check |
| --- | --- | --- | --- | --- |
| MG24:1 | Typed Read, 9 | **N10:401** | **N11:301** | Setup Screen ✓, EAS: "K=1 FROM COMTEA (N11:301)" |
| MG24:2 | Typed Write, 11 | **N10:451** | **N11:351** | EAS: "K=1 TO COMTEA" |
| MG24:4 | Typed Read, 4 | **N7:430** | **file 13:566** (remote PLC) | — |
| MG24:5 | Typed Read, 4 | **N7:420** | **N7:654** (remote PLC) | EAS N7:420 has a description |
| MG24:6 | Typed Read, 4 | **N7:424** | **N7:205** (remote, word form) | EAS N7:424/N7:205 described |
| MG24:10 | Typed Read, 1 | **B3:200/4** (bit form) | **B3:105/0** (bit form) | EAS B3:105 = MMI_WORD_7 |

Raw words, for audit:
MG24:1 local 0x0700, 0x0AFF, 0x9101, 0x0404; remote 0x0700,
0x0BFF, 0x2D01, 0x0400. MG24:2 local 0x0AFF, 0xC301, 0x0404;
remote 0x0BFF, 0x5F01, 0x0400. MG24:4 local 0x07FF, 0xAE01,
0x0404; remote 0x0DFF, 0x3602, 0x0400. MG24:5 local 0x07FF,
0xA401, 0x0404; remote 0x07FF, 0x8E02, 0x0400. MG24:6 local
0x07FF, 0xA801, 0x0404; remote 0x07CD, 0x0400. MG24:10 local
0x03C8, 0x0304; remote 0x0369, 0x0300.

Note MG24:4's remote file 13 and MG24:5/6's remote N7 are
addresses in the *remote* processor (station 05), not this
one — the same file number means different things locally
and remotely.

Integer blocks (status word 0xC000; block ends at its
terminator word `0x04xx`; the local destination is the first
word after the block — confirmed by N12:220's Setup Screen).
Layout: w1 = command/DLEN byte pair (lo 7 = Typed Read,
lo 5 = PLC-3 style), w2 = size in elements, w3 =
`(channel << 8) | station` (hi 04 = 1A, 06 = 2A; lo =
station, decimal = octal value entered), w4/w5 = command
parameters, w6.. = remote address segment (same short/long
form as the MG blocks). There is no port field on the
integer-block dialog — channel comes from w3 only.

  N12:220 (9-word block, 220–228) — CONFIRMED by Setup Screen:
    PLC-5 Typed Read, local N12:230, size 1, remote B3:18,
    station 7 octal, Local. w1=7, w2=1, w3=0x0407, w4=12,
    w5=0xE604, addr 0x0700, 0x0312 (file 3, element 18),
    0x0403.
  N12:231 (9-word block, 231–239) — decoded by same rule:
    Typed Read, size 1, station 7, channel 1A, remote N7:0
    (addr 0x0700, 0x0700, 0x0404), local N12:240.
    w1=0x0107, w2=1, w3=0x0407, w4=12, w5=0xF004.
  N12:341 (9-word block, 341–349) — decoded by same rule:
    PLC-3 style, size 40, station 7, channel 1A,
    remote file 34:181 (addr 0x0700, 0x22B5, 0x0404),
    local N12:350. w1=5, w2=40, w3=0x0407, w4=10, w5=0x6F04.
  N12:351 (11-word block, 351–361) — decoded by same rule:
    PLC-3 style, size 7, station 7, channel 2A,
    remote file 12:390 long form (addr 0x0106, 0x0700,
    0x0CFF, 0x8601, 0x0404), local N12:362.
    w1=0x0105, w2=7, w3=0x0607, w4=12, w5=0xFF6D.

## 3. Cross-reference: what writes to / reads from the local buffers

- `N7:255` is written by a MOV (S:21 → N7:255, in File 5,
  `4_11_7_11`) — consistent with a local buffer base at
  file 7 / element 255 for the station-05 reads.
- `N7:127` and `B3:18` each have one ladder hit; `N10:255`,
  `N11:255`, `N10:175`, `N11:191` have none — so the local
  buffers for MG24:1/2 and the N12 messages are reached
  through the control-block address itself, COP/MOV blocks
  with length, or indirect addressing, not a single
  XIC/OTE on the base word. Do not claim a buffer is
  "unused" from a base-word search alone.
- Gating is timer-done in every case (T4:191/192/150/255/256/
  295) or the control word's own /15 bit (N12:220/231/341/351)
  — the MSGs are cyclic, not event-driven; they re-fire
  every timer cycle while the rung condition holds.

## 4. Open items (exactly what still needs a screen)

1. ~~One Setup Screen — MG24:1 (File 9 Rung 94)~~ Done
   2026-12-29: Typed Read, local N10:401, 9 elements, port 1A,
   remote N11:301, node 027 octal, Local — confirms the
   byte-swapped element decode for all MG blocks.
2. ~~One Setup Screen for an integer block (N12:220)~~ Done
   2026-12-29: Typed Read, local N12:230, size 1, remote
   B3:18, station 7 octal, Local — confirms w2=size,
   w3=(channel<<8)|station, and local = word after the
   block's terminator word. N12:231/341/351 decoded by the
   same rule; only their command names (w1 lo 5 vs 7) remain
   inferred.
3. Physical trunk walk: station 027 (COMTEA), station 05
   (Poly), station 011 (MG24:10 target) on 1A; 2A's single
   user (N12:351) on 2A. None of these stations is yet
   `VERIFIED` against a plate/SW1 photo.