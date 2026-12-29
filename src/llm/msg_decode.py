#!/usr/bin/env python3
"""Decode the 10 MSG control blocks in CONVEYOR.PC5 from the DATA
section (method: rung -> control block -> DATA lookup).

MG blocks (56-word elements, RM005/RM022 layout):
  w0 status, w1 .ERR, w2 .RLEN, w3 .DLEN, w4 modifiers,
  w6 port ID (0x1000 = 1A), w7 command/pushwheel
  (0x0F68 read, 0x0F67 write), w8 station/node (stored decimal;
  DH+ entry is octal), w14.. local address segment,
  w24.. remote address segment. Address segment words are
  DF1-style: (file << 8) | element-byte, followed by an
  extension word and a terminator word (0x04xx / 0x03xx) --
  confirm the extension word against one Setup Screen.

N integer blocks (11-14 words, classic DH+):
  w0 status, w1 (hi=DLEN?, lo=RLEN), w2 ?, w3 command/channel,
  w4 file?, w5 ?, w6.. address segment as above.
  Block length varies by command (11-15 words per RM001);
  N12:351's segment starts one word later (14-word form).

Usage: python3 msg_decode.py CONVEYOR.PC5
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pc5_to_markdown import parse_pc5, tokenise_rung


def fmt_addr(words):
    """Render an address segment as DF1-style file/element words."""
    out = []
    for v in words:
        if v is None or v == 0:
            break
        out.append(f"0x{v & 0xFFFF:04X} (file {v >> 8 & 0xFF}, elem-byte {v & 0xFF})")
    return " ".join(out) or "(none)"


def decode_addr(seg):
    """Decode an address segment starting with the 0x0700 header word.

    Long form (element >= 256 or bit-packed): [0x0700,
    (file << 8) | 0xFF, byte-swapped element ((lo << 8) | hi),
    terminator 0x04xx]. Short form: [0x0700,
    (file << 8) | element-byte, (type << 8) | bit] -- word3 hi
    03 = bit address, 04 = word address.
    """
    if len(seg) < 2 or seg[0] is None:
        return "(none)"
    if len(seg) >= 3 and seg[1] is not None and (seg[1] & 0xFF) == 0xFF:
        elem = ((seg[2] & 0xFF) << 8) | (seg[2] >> 8 & 0xFF)
        term = f", terminator 0x{seg[3] & 0xFFFF:04X}" if len(seg) > 3 and seg[3] else ""
        return f"file {seg[1] >> 8} element {elem}{term}"
    if len(seg) >= 3 and seg[2] is not None:
        kind = "bit" if (seg[2] >> 8 & 0xFF) == 3 else "word"
        return (f"file {seg[1] >> 8} element-byte {seg[1] & 0xFF} "
                f"({kind} address, sub {seg[2] & 0xFF})")
    return fmt_addr(seg)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    parsed = parse_pc5(Path(argv[1]))
    for prog in parsed["programs"]:
        for rung in prog["rungs"]:
            toks = tokenise_rung(rung["body"])
            if not any(t.upper() == "MSG" for t in toks):
                continue
            ctrl = next((toks[j + 1] for j, t in enumerate(toks)
                         if t.upper() == "MSG" and j + 1 < len(toks)), "?")
            print(f"File {prog['number']} Rung {rung['rung']} MSG {ctrl}")
            m = re.match(r"([A-Z]+)(\d+):(\d+)", ctrl.upper())
            if not m:
                print("  (control block address not parsed)")
                continue
            key, elem = f"{m.group(1)}{m.group(2)}", int(m.group(3))
            words = parsed["data_files"].get(key, {}).get("words", {})
            if key.startswith("MG"):
                base = elem * 56
                get = lambda i: words.get(base + i)
                print(f"  RLEN={get(2)} DLEN={get(3)} ERR={get(1)} "
                      f"modifiers w4={get(4)} port w6=0x{get(6) & 0xFFFF:04X} "
                      f"command w7=0x{get(7) & 0xFFFF:04X} "
                      f"station w8={get(8)} (decimal; octal {oct(get(8))[2:]})")
                print(f"  local  w14..: {decode_addr([get(i) for i in range(14, 23)])}")
                print(f"  remote w24..: {decode_addr([get(i) for i in range(24, 35)])}")
            else:
                print(f"  w0..w10: {[words.get(elem + i) for i in range(11)]}")
                print(f"  address w6..: {fmt_addr([words.get(elem + i) for i in range(6, 11)])}")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))