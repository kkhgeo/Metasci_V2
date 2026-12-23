#!/usr/bin/env python3
"""number.py - one shared set of [P#-S#] addresses for a paper.

Lenses A, W and C quote sentences by address. If each lens numbered the paper for
itself, the same sentence would get different addresses. So the numbering is done
once, here, and every lens copies it from numbered.txt.

A PDF does not record where paragraphs begin. The script guesses, the reader
corrects the guess, and the script numbers from the corrected list:

    python3 number.py <corpus>/papers/<slug> --propose    writes paragraphs.tsv
    (read paragraphs.tsv against the pages and correct it)
    python3 number.py <corpus>/papers/<slug>              writes numbered.txt

paragraphs.tsv has one row per block, in reading order: section, kind, first words.
kind is `text` (a paragraph, gets a number), or `heading`, `caption`, `table` or
`other` (kept in place, marked, not numbered). A row can be added, deleted or given
another kind; the first words must be copied from the section file, long enough to
occur only once after the previous row.

Paragraphs run P1..Pn through the whole paper in printed order; sentences restart
at S1 in each paragraph. The abstract is not numbered.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

__version__ = "1.0.0"
KINDS = ("text", "heading", "caption", "table", "other")

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ABBREV = re.compile(
    r"(?:\b(?:et al|e\.g|i\.e|cf|vs|ca|approx|resp|Figs?|Tables?|Tab|Eqs?|Refs?|Secs?|Nos?|no|vol|pp|"
    r"Dr|Prof|St|Mt|Inc|Ltd|Co|Suppl|sp|spp|subsp|var|a\.m|p\.m)|\b[A-Z])\.$")
CAPTION = re.compile(r"(?:Fig(?:ure|\.)?|Table|Scheme|Plate)\s*S?\d+\s*[.:|]?\s", re.I)


def sentences(text: str) -> list[str]:
    text = " ".join(text.split())
    out, start = [], 0
    for m in re.finditer(r"[.!?][\"'”’)\]]*\s+(?=[\"'“‘(\[]?[A-Z0-9가-힣δΔ])", text):
        head = text[start:m.end()].rstrip()
        if ABBREV.search(head) or re.search(r"\d\.$", head) and text[m.end()].isdigit():
            continue
        out.append(head)
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def order_of(paper: Path) -> list[str]:
    man = json.loads((paper / "manifest.json").read_text(encoding="utf-8"))
    order = man.get("prep", {}).get("section_order") or list("IMRDC")
    return [s for s in order if s != "A" and (paper / "sections" / f"{s}.txt").exists()]


def propose(text: str) -> list[tuple[str, str]]:
    lines = [l for l in text.split("\n") if l.strip()]
    width = statistics.median([len(l) for l in lines if len(l) > 30] or [80])
    rows, prev = [], None
    for i, line in enumerate(lines):
        s = " ".join(line.split())
        first = " ".join(s.split()[:9])
        prose = len(re.findall(r"[A-Za-z가-힣]{2,}", s))
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if CAPTION.match(s) and (prev is None or re.search(r"[.!?)\]]\s*$", prev) or len(prev) < 0.75 * width):
            kind = "caption"
        elif len(s) < 0.75 * width and s[:1].isupper() | bool(re.match(r"\d+(\.\d+)*\.?\s+[A-Z]", s)) \
                and 0 < prose <= 12 and not re.search(r"[.,;:]$", s) and nxt[:1].isupper() \
                and (prev is None or re.search(r"[.!?)\]]\s*$", prev) or len(prev) < 0.75 * width):
            kind = "heading"
        elif prev is None and len(s) < 60 and not re.search(r"[.,;]$", s):
            kind = "heading"
        elif prev is None or rows and rows[-1][0] == "heading" and rows[-1][2] == i - 1:
            kind = "text"
        elif re.search(r"[.!?][\"”)\]]*\s*$", prev) and len(prev) < 0.85 * width and re.match(r"[\"“(]?[A-Z가-힣δ]", s) \
                and prose >= 4:
            kind = "text"
        else:
            prev = line
            continue
        rows.append((kind, first, i))
        prev = line
    return [(k, f) for k, f, _ in rows]


def main() -> None:
    ap = argparse.ArgumentParser(description="Number the paragraphs and sentences of one paper.")
    ap.add_argument("paper", help="<corpus>/papers/<slug>")
    ap.add_argument("--propose", action="store_true", help="write a first paragraphs.tsv to correct")
    ap.add_argument("--force", action="store_true", help="with --propose: overwrite paragraphs.tsv")
    args = ap.parse_args()
    paper = Path(args.paper)
    if not (paper / "manifest.json").exists():
        sys.exit(f"number.py: no manifest.json under {paper}; run prep.py first")
    order = order_of(paper)
    tsv = paper / "paragraphs.tsv"
    texts = {s: (paper / "sections" / f"{s}.txt").read_text(encoding="utf-8") for s in order}

    if args.propose:
        if tsv.exists() and not args.force:
            sys.exit(f"number.py: {tsv} exists; it may hold corrections. --force overwrites it")
        rows = [(s, k, f) for s in order for k, f in propose(texts[s])]
        tsv.write_text("section\tkind\tfirst_words\n"
                       + "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
        n = sum(1 for r in rows if r[1] == "text")
        print(f"# number.py v{__version__}\nwrote {tsv}: {len(rows)} blocks, {n} paragraphs guessed")
        print("Read it against the pages, correct it, then run without --propose.")
        return

    if not tsv.exists():
        sys.exit("number.py: no paragraphs.tsv; run with --propose first")
    blocks: dict[str, list[tuple[str, int]]] = {s: [] for s in order}
    errors, at = [], {s: 0 for s in order}
    for n, ln in enumerate(tsv.read_text(encoding="utf-8").splitlines(), 1):
        if n == 1 or not ln.strip() or ln.startswith("#"):
            continue
        parts = ln.split("\t")
        if len(parts) != 3 or parts[0] not in texts or parts[1] not in KINDS or not parts[2].strip():
            errors.append(f"line {n}: expected section<TAB>kind<TAB>first words, got {ln[:70]!r}")
            continue
        sid, kind, words = parts
        m = re.compile(r"\s+".join(map(re.escape, words.split()))).search(texts[sid], at[sid])
        if not m:
            errors.append(f"line {n}: not found in {sid}.txt after the previous row: {words!r}")
            continue
        blocks[sid].append((kind, m.start()))
        at[sid] = m.end()
    for sid in order:
        lead = texts[sid][:blocks[sid][0][1]] if blocks[sid] else texts[sid]
        if lead.strip():
            errors.append(f"{sid}.txt: {len(lead)} characters before the first block belong to no row")
    if errors:
        print("number.py: nothing written", file=sys.stderr)
        for e in errors:
            print("  " + e, file=sys.stderr)
        sys.exit(1)

    out, p, total, long = [], 0, 0, []
    for sid in order:
        out.append(f"\n## {sid}\n")
        bl = blocks[sid]
        for i, (kind, start) in enumerate(bl):
            chunk = texts[sid][start:bl[i + 1][1] if i + 1 < len(bl) else None]
            if kind != "text":
                out.append(f"[{kind}] {' '.join(chunk.split())}\n")
                continue
            p += 1
            sents = sentences(chunk)
            total += len(sents)
            if len(sents) > 14:
                long.append(f"P{p} ({len(sents)})")
            out += [f"[P{p}-S{j}] {s}" for j, s in enumerate(sents, 1)] + [""]
    (paper / "numbered.txt").write_text(
        "# Addresses for every lens. Generated by number.py from sections/ and paragraphs.tsv.\n"
        + "\n".join(out), encoding="utf-8")
    print(f"# number.py v{__version__}\nwrote {paper / 'numbered.txt'}: "
          f"{p} paragraphs, {total} sentences, sections {' '.join(order)}")
    if long:
        print(f"  check: long paragraphs, a missed break is likely: {', '.join(long)}")


if __name__ == "__main__":
    main()
