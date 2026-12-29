#!/usr/bin/env python3
"""Parse a RSLogix 5 Complete Program Save (.PC5, ASCII) + ASCII export
into LLM-ready Markdown chunks + JSON sidecars.

Usage:
    python3 pc5_to_markdown.py CONVEYOR.PC5 [--ascii CONVEYOR.EAS] \
        [--out artifacts/llm-export/2026-12-29/parsed] [--pc5-sha256 HASH]

No dependencies. Section handling per RSLogix 5 Getting Results Guide
(LG5-GR002): header, DATA, PROJECT, LADDER/SFC/ST, FORCE, CONFIG
(channel configuration). Real .PC5 DATA values live on
`% LABEL % 0X.... / decimal` lines (8-10 words per line, base word
from the label); continuation lines follow a label. Rung comments
live on `% Rung: n %` / TITLE / RUNG DESCRIPTION lines before the
SOR. Unknown sections are recorded verbatim in UNRESOLVED.md, never
dropped silently. Rung order/numbers are preserved as exported
(the % Rung number is kept when present).
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ADDR_RE = re.compile(
    r"\b(?:[A-Z][A-Z0-9]{0,3}:?\d{1,4}(?:\.\w+)?(?:/\d{1,2})?|"
    r"[A-Z]\d{1,2}/\d{1,2}|[IO]:\d{1,3}(?:/\d{1,2})?)\b"
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_symbols(ascii_path: Path | None):
    """{address: (symbol, description)} from an ASCII export.

    EAS/CSV form: "ADDR","0","SYMBOL","desc part","desc part",...
    Description is split across several quoted fields; join the
    non-empty tail fields. Fixed-column SY5/SY6 are not parsed
    here -- use --ascii on the .EAS export.
    """
    symbols = {}
    if not ascii_path or not ascii_path.exists():
        return symbols
    text = ascii_path.read_text(errors="replace")
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith('"'):
            continue
        try:
            fields = next(csv.reader([line], quotechar='"'))
        except Exception:
            continue
        if len(fields) < 3:
            continue
        addr = fields[0].strip().upper()
        if not ADDR_RE.fullmatch(addr):
            continue
        sym = fields[2].strip()
        desc = " ".join(f.strip() for f in fields[3:8] if f.strip())
        if sym or desc:
            symbols[addr] = (sym, desc)
    return symbols


def resolve(addr, symbols):
    hit = symbols.get(addr.upper())
    if hit and (hit[0] or hit[1]):
        label = hit[0] or addr
        return f"[{addr} | {label}" + (f" — {hit[1]}]" if hit[1] else "]")
    return f"[{addr} | NO SYMBOL]"


def tokenise_rung(body: str):
    tokens, buf, in_quote = [], "", False
    for ch in body:
        if ch == '"':
            in_quote = not in_quote
            buf += ch
        elif ch.isspace() and not in_quote:
            if buf:
                tokens.append(buf)
                buf = ""
        else:
            buf += ch
    if buf:
        tokens.append(buf)
    return tokens


def parse_value(tok):
    try:
        if tok.upper().startswith("0X"):
            return int(tok, 16)
        return float(tok) if ("." in tok or "E" in tok.upper()) else int(tok)
    except ValueError:
        return None


def parse_pc5(path: Path):
    text = path.read_text(errors="replace")
    result = {
        "header": None,
        "data_files": {},   # key -> {'range': (first,last), 'words': {idx: int}}
        "project_names": {},
        "programs": [],
        "force": [],
        "channel": [],
        "unresolved": [],
    }
    section = None
    current_program = None
    current_data_key = None
    next_data_index = None   # next word index to fill in current DATA file
    pending_comment = []     # % Rung / TITLE lines awaiting next SOR

    def store_data_word(idx, val):
        if current_data_key is not None:
            result["data_files"][current_data_key]["words"][idx] = val

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        upper = line.upper()
        if upper.startswith("START ") and result["header"] is None:
            result["header"] = line
            section = "header"
            continue
        m = re.match(r"DATA\s+([A-Z]{1,2})(\d*):(\d+)", upper)
        if m:
            current_data_key = f"{m.group(1)}{m.group(2)}"
            last = int(m.group(3))
            result["data_files"].setdefault(
                current_data_key, {"range": (0, last), "words": {}})
            next_data_index = None
            section = "data"
            continue
        if upper.startswith("PROJECT"):
            for mm in re.finditer(r'(\d+)\s+"([^"]*)"', line):
                result["project_names"][int(mm.group(1))] = mm.group(2)
            section = "project"
            continue
        if section == "project":
            mm = re.match(r'\s*(\d+)\s+"([^"]*)"', line)
            if mm:
                result["project_names"][int(mm.group(1))] = mm.group(2)
                continue
            if not line.strip():
                continue
            section = None  # fall through to other handlers
        m = re.match(r"(LADDER|SFC|STRUCTURED\s+TEXT|ST)\s+(\d+)", upper)
        if m:
            current_program = {
                "kind": m.group(1).title(), "number": int(m.group(2)),
                "name": result["project_names"].get(int(m.group(2)), ""),
                "rungs": [],
            }
            result["programs"].append(current_program)
            pending_comment = []
            section = "program"
            continue
        if upper == "FORCE":
            section = "force"
            continue
        if upper.startswith("CONFIG $"):
            section = "channel"
            result["channel"].append(line)
            continue
        if upper.startswith(("CHANNEL", "PLC5_", "COMMS")):
            section = "channel"
            result["channel"].append(line)
            continue

        # --- section-specific lines ---
        if section == "data" and current_data_key is not None:
            if line.startswith("%"):
                # % LABEL % values...  (label may be O:000, B3:0, $4:2:0)
                parts = line.split("%")
                label = parts[1].strip() if len(parts) > 2 else ""
                rest = " ".join(parts[2:]).strip() if len(parts) > 2 else ""
                nums = re.findall(r"(\d+)$", label)
                if nums:
                    base = int(nums[-1])
                    # MG elements are 56-word blocks: label is the
                    # ELEMENT number, continuations fill base..base+55.
                    # T/C/R/BT labels are word offsets (values inline).
                    if current_data_key and current_data_key.startswith("MG"):
                        base = int(nums[-1]) * 56
                    next_data_index = base  # continuations fill from here
                    for tok in rest.split():
                        val = parse_value(tok)
                        if val is None:
                            result["unresolved"].append(
                                f"line {lineno}: data value not numeric: {tok}")
                        else:
                            store_data_word(base, val)
                            base += 1
                    next_data_index = base
                    continue
                if rest:
                    result["unresolved"].append(
                        f"line {lineno}: data label without base: {line}")
                continue
            vals = line.split()
            parsed = [parse_value(v) for v in vals]
            if parsed and all(v is not None for v in parsed):
                if next_data_index is None:
                    result["unresolved"].append(
                        f"line {lineno}: data continuation with no base: {line}")
                else:
                    for val in parsed:
                        store_data_word(next_data_index, val)
                        next_data_index += 1
                continue
            result["unresolved"].append(
                f"line {lineno}: data value line not numeric: {line}")
            continue

        if section == "program" and current_program is not None:
            if line.startswith("%"):
                pending_comment.append(line)
                continue
            if upper.startswith("SOR"):
                body = line[3:].strip()
                if body.upper().endswith(" EOR"):
                    body = body[:-4].rstrip()
                rung_no = len(current_program["rungs"]) + 1
                for c in pending_comment:
                    mm = re.search(r"% Rung:\s*(\d+)", c, re.I)
                    if mm:
                        rung_no = int(mm.group(1))
                        break
                current_program["rungs"].append(
                    {"rung": rung_no, "body": body,
                     "comment": pending_comment})
                pending_comment = []
                continue
            if upper.startswith("EOR"):
                continue
            if upper.startswith(("TITLE:", "RUNG DESCRIPTION:")) or \
                    pending_comment and not upper.startswith("SOR"):
                pending_comment.append(line)
                continue
            if current_program["rungs"]:
                current_program["rungs"][-1]["body"] += " " + line
            else:
                result["unresolved"].append(
                    f"line {lineno}: program line outside rung: {line}")
            continue

        if section == "channel":
            result["channel"].append(line)
            continue
        if section == "force":
            result["force"].append(line)
            continue
        result["unresolved"].append(f"line {lineno}: {line}")
    return result


def referenced_addresses(parsed):
    refs = set()
    for prog in parsed["programs"]:
        for rung in prog["rungs"]:
            for tok in tokenise_rung(rung["body"]):
                if ADDR_RE.fullmatch(tok.upper()):
                    refs.add(tok.upper())
    return refs


def jsr_tree(parsed):
    tree = defaultdict(list)
    for prog in parsed["programs"]:
        for rung in prog["rungs"]:
            toks = tokenise_rung(rung["body"])
            for i, tok in enumerate(toks):
                if tok.upper() == "JSR" and i + 2 < len(toks):
                    tree[prog["number"]].append(
                        f"rung {rung['rung']} -> file {toks[i+1]} rung {toks[i+2]}")
    return tree


def render_rung(rung, symbols):
    out = []
    for tok in tokenise_rung(rung["body"]):
        out.append(resolve(tok, symbols) if ADDR_RE.fullmatch(tok.upper()) else tok)
    text = f"**Rung {rung['rung']}:** SOR " + " ".join(out) + " EOR"
    if rung.get("comment"):
        text += "\n> Comment (from export): " + " ".join(
            c.strip() for c in rung["comment"] if c.strip())
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pc5", type=Path)
    ap.add_argument("--ascii", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=Path("parsed"))
    ap.add_argument("--pc5-sha256", default=None)
    args = ap.parse_args(argv)
    if not args.pc5.exists():
        print(f"missing .PC5: {args.pc5}", file=sys.stderr)
        return 2
    digest = args.pc5_sha256 or sha256(args.pc5)
    parsed = parse_pc5(args.pc5)
    symbols = load_symbols(args.ascii)
    refs = referenced_addresses(parsed)
    args.out.mkdir(parents=True, exist_ok=True)

    msg_index = []
    for prog in parsed["programs"]:
        for rung in prog["rungs"]:
            rt = tokenise_rung(rung["body"])
            if any(t.upper() == "MSG" for t in rt):
                ctrl = next((rt[j + 1] for j, t in enumerate(rt)
                             if t.upper() == "MSG" and j + 1 < len(rt)), "?")
                msg_index.append(
                    f"File {prog['number']} Rung {rung['rung']} (control {ctrl})")

    for prog in parsed["programs"]:
        stem = f"LADDER-{prog['number']}"
        if prog.get("name"):
            stem += "-" + re.sub(r"[^A-Za-z0-9_-]+", "_", prog["name"])
        md = [f"# {stem}\n", f"Source: `{args.pc5.name}` sha256 `{digest}`",
              f"Kind: {prog['kind']}  File: {prog['number']}  "
              f"Name: {prog.get('name') or '(unnamed)'}  "
              f"Rungs: {len(prog['rungs'])}\n"]
        for rung in prog["rungs"]:
            md.append(render_rung(rung, symbols))
            md.append("")
        (args.out / f"{stem}.md").write_text("\n".join(md))
        (args.out / f"{stem}.json").write_text(json.dumps(
            {"file": prog["number"], "kind": prog["kind"],
             "name": prog.get("name", ""),
             "rungs": [{"rung": r["rung"], "body": r["body"],
                        "comment": r.get("comment", [])}
                       for r in prog["rungs"]]}, indent=2))

    # DATA.md: ranges always kept; word values kept when non-zero or
    # their word is referenced (B/S words pack 16 bits — expand note).
    lines = ["# DATA — referenced / non-zero words only\n",
             f"Source: `{args.pc5.name}` sha256 `{digest}`\n",
             "B/S/I/O words are 16-bit packs in the .PC5 DATA section; "
             "bit-level references (e.g. B3/12) map to word 0, bit 12.\n"]
    for key in sorted(parsed["data_files"]):
        info = parsed["data_files"][key]
        rng = info.get("range")
        lines.append(f"## {key} (defined range {rng[0]}–{rng[1]})")
        kept = []
        for idx in sorted(info.get("words", {})):
            val = info["words"][idx]
            addr = (f"{key}/{idx}" if key[:1] in "BS" else f"{key}:{idx}")
            if val != 0 or addr.upper() in refs:
                shown = (f"{val} (0x{val & 0xFFFF:04X})"
                         if isinstance(val, int) else repr(val))
                kept.append(f"- `{addr}` word {idx} = {shown}")
        lines.append("\n".join(kept) if kept else
                     "- (all words elided: unreferenced and zero; "
                     "range preserved above)")
        lines.append("")
    (args.out / "DATA.md").write_text("\n".join(lines))

    tree = jsr_tree(parsed)
    idx = ["# INDEX — CONVEYOR (.PC5 parse)\n",
           f"Source: `{args.pc5.name}` sha256 `{digest}`",
           f"Header: `{parsed['header'] or 'MISSING'}`",
           f"Program files: {len(parsed['programs'])}  "
           f"Data files: {len(parsed['data_files'])}  "
           f"MSGs: {len(msg_index)}  Symbols resolved: "
           f"{len([a for a in refs if a in symbols])}/{len(refs)}\n"]
    idx.append("## Program files")
    for p in parsed["programs"]:
        idx.append(f"- File {p['number']} ({p['kind']}) "
                   f"{p.get('name') or '(unnamed)'} — {len(p['rungs'])} rungs")
    idx.append("\n## JSR call tree")
    idx.extend([f"- File {k}: {', '.join(v)}" for k, v in sorted(tree.items())]
               or ["- (no JSR found)"])
    idx.append("\n## MSG index (destinations encoded in MG24 data file)")
    idx.extend([f"- {m}" for m in msg_index] or ["- (none)"])
    idx.append("\n## Data files (ranges)")
    for k in sorted(parsed["data_files"]):
        idx.append(f"- {k}: {parsed['data_files'][k].get('range')}")
    idx.append("\n## Channel configuration (raw CONFIG sections)")
    idx.extend([f"- {c}" for c in parsed["channel"]] or ["- (none parsed)"])
    (args.out / "INDEX.md").write_text("\n".join(idx))
    (args.out / "UNRESOLVED.md").write_text(
        "# UNRESOLVED\n\n" + ("\n".join(parsed["unresolved"]) or "(none)\n"))
    print(f"parsed {len(parsed['programs'])} program files, "
          f"{len(parsed['data_files'])} data files, "
          f"{len(msg_index)} MSGs -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())