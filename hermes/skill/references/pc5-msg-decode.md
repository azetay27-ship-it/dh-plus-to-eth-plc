# `.PC5` MSG Decode — control blocks in the DATA section

Topic depth for `dh-plus-to-eth-plc`. Parser: `src/llm/pc5_to_markdown.py`;
decoder: `src/llm/msg_decode.py` (`python3 src/llm/msg_decode.py CONVEYOR.PC5`).
Sources: 1785-RM001 Ch.16, 1785-RM005, 1785-UM022. Vendor blog layouts
(14 vs 56 vs 124 words) conflict — trust the manual, then verify against
this export's values before generalizing.

## Procedure

1. Find every `MSG` in `SOR ... MSG <control> ... EOR` (count `SOR` lines
   per program file; the parsed rung count must equal it).
2. Read the control block from `DATA` — never from the rung. The rung
   shows only the gating contact (timer `.DN` or control-word `/15`).
3. Decode by block type (below), then cross-reference the local
   address in the ladder: a base-word search alone misses COP/MOV
   blocks with a length and indirect addressing — check the block
   start, not just the base word, before calling a buffer unused.
4. Decode from DATA first; ask for a Setup Screen only for a field the
   words leave ambiguous (one screen pins a whole block family —
   e.g. MG24:1 resolves the extension word for all six MG blocks).

## MG blocks (56-word elements)

`% MG24:<element> %` labels are ELEMENT numbers, not word offsets:
the element's words start at `element * 56` (continuation lines fill
sequentially). T/C/R/BT labels, by contrast, are word offsets with
values inline — only MG (and PD/ST if present) use element blocks.

Per element (RM005/UM022): w0 status, w1 `.ERR`, w2 `.RLEN`
(requested length), w3 `.DLEN`, w4 modifiers, w6 port ID,
w7 command/pushwheel, w8 station/node, w14.. local address
segment, w24.. remote address segment. In this export:

- w6 `0x1000` = channel 1A in every MG block. Channel is in the
  block, not the rung — a channel can look unused while six MSGs
  ride it.
- w4 16 + w7 `0x0F68` = read; w4 18 + w7 `0x0F67` = write.
- w8 station is stored DECIMAL; DH+ entry is octal (23 stored
  = node 027 octal, 9 = 011). Convert on read, never write octal
  into a decimal table.
- Address segment (confirmed against a Setup Screen): constant
  `0x0700` header, then long form `(file << 8) | 0xFF` + a
  byte-swapped element word (`element = (lo_byte << 8) | hi_byte`;
  e.g. `0x9101` → 401, `0x2D01` → 301), then a `0x04xx`
  terminator (low byte 4 = local, 0 = remote). Short form for
  single-element/bit addresses: `(file << 8) | element-byte`
  followed by `(type << 8) | sub` (hi 03 = bit, 04 = word).
  Decode from DATA first; one Setup Screen then pins the whole
  family — do not ask for ten screens when one resolves the rule.

## N integer blocks (classic DH+, 9–11 words here)

Block ends at its terminator word `0x04xx`; the local
Destination is the first word *after* the block — it is not
stored inside the block (confirmed: N12:220, 9-word block
220–228, local N12:230). Layout: w0 status (`0xC000` seen),
w1 command/DLEN pair (lo 7 = Typed Read, lo 5 = PLC-3 style),
w2 = size in elements, w3 = `(channel << 8) | station`
(hi 04 = 1A, 06 = 2A; lo = station, decimal = octal value
entered), w4/w5 command parameters, w6.. = remote address
segment in the same `0x0700` header / long-short form as MG.
The integer-block dialog has no port field — channel comes
from w3 only.

- Integer blocks are the only way to see a second DH+ channel
  in use: here three of four N12 blocks are 1A and one
  (N12:351) is 2A, so 2A has exactly one user. Count channel
  users from decoded blocks, never from channel presence alone.

## Ethernet conversion (5/80E, port 2)

- Ethernet MSGs use the MG file only — integer blocks are
  1A-only, so every N-block MSG must be converted to MG.
- An Ethernet MSG consumes **two consecutive MG elements**
  (first = message, second = destination address), starting
  on an **even** element; re-enter each MSG at its new
  control-block address. MG is 56-word fixed, so re-allocation
  costs no ladder change beyond the MSG rung itself.
- Port 2 replaces the octal node with a full IP address;
  command, size, local/remote addresses, and gating stay.
  First pivot (worked example): `MG24:1` → `MG24:0` — the
  odd single DH+ element (words 56–111) becomes the
  destination-address half of the even pair 0/1; the message
  half is new words 0–55. The rung operand becomes `MG24:0`,
  not a word offset, and a timer-gated MSG (T4:191/DN) needs
  no status-bit remap.
  The gating contact does not stay verbatim: integer word 0
  puts EN/ST/DN/ER on bits 15/14/13/12, MG word 0 on
  bits 7/6/5/4 — remap `XIO <N>:<base>/15` to
  `XIO MG<file>:<even>/7` on conversion.
  A DH+ peer still needs a 5/80E or a DH+→Ethernet bridge
  with an IP before its MSGs can move — move one peer at a time.

## Validation

- Parsed rung count per file == raw `SOR` count (3,533 total
  here); `UNRESOLVED.md` empty; MSG count re-run from the top
  (a search pane hides the MSG on the next rung).
- IOC `.XML`: render a slot table (`Chassis_*` → `slot`
  `ModuleType`/`Description`/`IOPoints`) as `CHASSIS.md`;
  the XML module census, not the screenshot, is the
  slot-accurate I/O source.
