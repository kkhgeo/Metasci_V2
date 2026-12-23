#!/usr/bin/env python3
"""prep.py - Stage 0 of extraction-style-v2.

Turns one paper into the fixed on-disk layout every lens reads:

    <corpus>/papers/<slug>/
        source.<ext>        copy of the input
        body.txt            normalized text, back matter and page furniture removed
        sections/A.txt      front matter and abstract
        sections/I.txt M.txt R.txt [D.txt] [C.txt]
        manifest.json       deterministic fields filled, judgment fields null

What it guards against, each seen on real papers:

  * words glued together ("groundwaterresources"). One extractor lost 84% of the
    function words of a paper and nothing said so. Every extractor installed is run
    and the least damaged text is used; heavy damage stops the script.
  * printer's ligatures, which make a count of "significant" return 0.
  * words split at a line end, without breaking "long-term" or "pre- and post-".
  * page headers repeated on every page, and references, funding or licence text
    counted as the author's prose.
  * a section split at the wrong place. Headings must be whole lines. When a
    required one is missing the script stops and prints what it saw.

USAGE
    python3 prep.py paper.pdf --slug kim-2015-nitrate-iso --out <corpus-root>
    python3 prep.py paper.pdf --slug s --out . --dry-run
    python3 prep.py paper.pdf --slug s --out . --marks "I=Nitrate is the most;R=3. Evaluating"
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

__version__ = "2.0.0"

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SECTION_ORDER = ["A", "I", "M", "R", "D", "C"]
# A (title, authors, abstract) is written out but never part of a body figure.
BODY_SECTIONS = ["I", "M", "R", "D", "C"]
SECTION_NAMES = {
    "A": "Front matter / abstract", "I": "Introduction", "M": "Methods",
    "R": "Results", "D": "Discussion", "C": "Conclusions",
}

# Matched against a whole line, numbering removed, any letter case.
_TAILWORDS = r"(?:implications?|outlook|recommendations?|perspectives?|future \w+|conclusions?|limitations?|summary)"
HEADINGS = {
    "I": r"introduction(?: and (?:background|objectives?))?|background",
    "M": r"(?:study (?:area|site)s?(?:,| and|, and) )?(?:materials?|methods?|data)(?:(?:,| and|, and| &) (?:materials?|methods?|data|sampling|approach)){0,2}"
         r"|methodology|experimental(?: (?:section|methods?|procedures?))?|sampling and (?:analys[ie]s|analytical methods?|methods?)"
         r"|study (?:area|site)s? and sampling",
    "R": r"results?(?: (?:and|&) (?:discussions?|interpretations?))?",
    "D": rf"(?:general )?discussions?(?: (?:and|&) {_TAILWORDS})?",
    "C": rf"conclusions?(?: (?:and|&) {_TAILWORDS})?|summary(?: (?:and|&) {_TAILWORDS})?|concluding remarks|(?:implications|outlook)",
}
HEADINGS = {k: re.compile(rf"(?:{v})\s*:?", re.I) for k, v in HEADINGS.items()}
# A site description printed before the Methods heading belongs with the Methods.
SITE_RE = re.compile(r"(?:study (?:area|site|region)s?|site description|description of the study (?:area|site)"
                     r"|(?:hydro)?geological setting|geologic setting)\s*:?", re.I)
NUMBERING_RE = re.compile(r"^\s*(?:(?:\d{1,2}|[IVX]{1,4})\s*[.|)]?\s+|(?:\d{1,2})[.|)]\s*)")

# Back matter. The first group may stand alone or run into its text.
_BACK = (r"acknowledge?ments?|funding(?: statement| information| sources?)?|financial support"
         r"|(?:data|code)(?: and \w+)? availability(?: statement)?|availability of data(?: and materials?)?"
         r"|(?:credit )?author(?:ship)?s?['\u2019]? contributions?(?: statement)?|credit authorship.*"
         r"|declarations?(?: of .*)?|(?:conflicts?|declaration) of (?:competing )?interests?"
         r"|(?:competing|conflicting) (?:financial )?interests?(?: statement)?|ethic(?:s|al) .{0,30}"
         r"|supplementary (?:materials?|data|information)|supporting information|additional information"
         r"|appendix(?: [a-z0-9])?\.?|abbreviations|publisher['\u2019]?s note|open access")
BACK_LINE_RE = re.compile(rf"(?:{_BACK})\s*[:.]?", re.I)
BACK_RUNIN_RE = re.compile(
    r"(?:Acknowledge?ments?|Funding|Data [Aa]vailability(?: [Ss]tatement)?|Author [Cc]ontributions?|"
    r"Conflicts? of [Ii]nterest|Competing [Ii]nterests?|Supplementary (?:[Mm]aterials?|[Ii]nformation|[Dd]ata)|Open Access|"
    r"CRediT authorship contribution statement)[:.]?\s+[A-Z][a-z]*\b")
REFS_RE = re.compile(r"(?:references(?: and notes| cited)?|bibliography|literature cited)\s*[:.]?(?:\s*\[?1[\].].*)?", re.I)


# --------------------------------------------------------------------------- #
# reading: run every extractor, keep the least damaged text
# --------------------------------------------------------------------------- #

FUNC_RE = re.compile(r"(?<![A-Za-z])(?:the|of|and|in|to|is|was|were|for|with)(?![A-Za-z])", re.I)


def _pdfium(path: Path) -> list[str]:
    import pypdfium2
    doc = pypdfium2.PdfDocument(str(path))
    return [page.get_textpage().get_text_range() for page in doc]


def _pdftotext(path: Path) -> list[str]:
    exe = shutil.which("pdftotext")
    if not exe:
        raise ImportError("pdftotext")
    res = subprocess.run([exe, "-enc", "UTF-8", str(path), "-"], capture_output=True,
                         timeout=180, check=True)
    pages = res.stdout.decode("utf-8", "replace").split("\f")
    return pages[:-1] if pages and not pages[-1].strip() else pages


def _pypdf(path: Path) -> list[str]:
    import logging
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
    from pypdf import PdfReader
    return [page.extract_text() or "" for page in PdfReader(str(path)).pages]


# In order of preference: pdfium keeps two-column pages in reading order best,
# pdftotext sometimes prints a column or a caption in the middle of a sentence.
EXTRACTORS = [("pdfium", _pdfium), ("pypdf", _pypdf), ("pdftotext", _pdftotext)]


def read_pdf(path: Path) -> tuple[list[str], dict]:
    """Return (pages, report). Damage = function words missing against the best
    extractor, plus unreadable characters standing inside words."""
    got = {}
    for name, fn in EXTRACTORS:
        try:
            got[name] = fn(path)
        except ImportError:
            continue
        except Exception as exc:
            print(f"  ! {name} failed: {exc}", file=sys.stderr)
    if not got:
        sys.exit("prep.py: no PDF text extractor found.\n"
                 f'  install one with:  "{sys.executable}" -m pip install pypdfium2')
    stats = {}
    for name, pages in got.items():
        text = "\n".join(pages)
        words = len(re.findall(r"[A-Za-z]{2,}", text)) or 1
        letters = sum(map(len, re.findall(r"[A-Za-z]+", text))) or 1
        stats[name] = {
            "function_words": len(FUNC_RE.findall(text)),
            "letters": letters,
            "broken_words": round(len(re.findall(
                r"[A-Za-z][\x00-\x08\x0e-\x1f\ue000-\uf8ff\ufffd][a-z]", text)) / words, 4),
        }
    top = max(s["function_words"] for s in stats.values()) or 1
    for s in stats.values():
        s["damage"] = round((top - s["function_words"]) / top + s["broken_words"], 4)
    low = min(s["damage"] for s in stats.values())
    used = next(n for n in got if stats[n]["damage"] <= low + 0.03)   # EXTRACTORS order
    s = stats[used]
    return got[used], {"used": used, "damage": {n: v["damage"] for n, v in stats.items()},
                       "function_words_per_1000_letters": round(1000 * s["function_words"] / s["letters"], 1),
                       "broken_words": s["broken_words"]}


def looks_korean(text: str) -> bool:
    return len(re.findall(r"[가-힣]", text)) >= 0.5 * len(re.findall(r"[A-Za-z]", text)) > 0


# --------------------------------------------------------------------------- #
# cleaning
# --------------------------------------------------------------------------- #

def drop_page_furniture(pages: list[str]) -> tuple[list[str], list[str]]:
    """Remove lines that recur, digits aside, on many different pages: running
    headers, footers, page numbers. Short ones count only at a page edge."""
    def key(line: str) -> str:
        return re.sub(r"\d+", "#", " ".join(line.split()))

    split = [p.replace("\r\n", "\n").replace("\r", "\n").split("\n") for p in pages]
    if len(split) < 4:
        return ["\n".join(p) for p in split], []

    def edges(lines: list[str]) -> set[int]:
        full = [i for i, l in enumerate(lines) if l.strip()]
        return set(full[:4] + full[-4:])

    seen: dict[str, set[int]] = collections.defaultdict(set)
    for n, lines in enumerate(split):
        edge = edges(lines)
        for i, l in enumerate(lines):
            k = key(l)
            if k and (len(k) >= 15 or i in edge):
                seen[k].add(n)
    need = max(3, round(0.3 * len(split)))
    furniture = {k for k, where in seen.items() if len(where) >= need}
    out = []
    for lines in split:
        edge = edges(lines)
        out.append("\n".join(l for i, l in enumerate(lines)
                             if not (key(l) in furniture and (len(key(l)) >= 15 or i in edge))))
    return out, sorted(furniture)


def normalize(text: str) -> str:
    """NFKC folds ligatures and full-width forms into plain characters."""
    return unicodedata.normalize("NFKC", text)


def dehyphenate(text: str) -> str:
    """Rejoin words split at a line end; keep real hyphens.

    The paper itself decides. "ground-|water" is joined when the joined form occurs
    elsewhere or the halves are not both words of the paper; "long-|term" keeps its
    hyphen when "long-term" occurs elsewhere or both halves are words and "longterm"
    is not. "pre- and post-" is left alone."""
    text = text.replace("\u00ad\n", "\ufffe").replace("\u00ad", "")
    words = collections.Counter(re.findall(r"(?<![A-Za-z-])[a-z]+(?:-[a-z]+)*(?![A-Za-z-])", text.lower()))

    def glue(m: re.Match) -> str:
        a, b = m.group(1), m.group(2)
        lo, hi = a.lower(), re.match(r"[a-z]+", b).group()
        if words[lo + hi]:
            return a + b
        if words[f"{lo}-{hi}"]:
            return f"{a}-{b}"
        if len(lo) > 3 and len(hi) > 3 and words[lo] and words[hi]:
            return f"{a}-{b}"
        return a + b

    text = re.sub(r"([A-Za-z]+)(?:\ufffe\s*|[ ]?-[ \t]*\n\s*)([a-z]+)", glue, text)
    # "U-|Pb", "C3-|type", "10-|20": the hyphen is real
    text = re.sub(r"\ufffe\s*", "-", text)

    def loose(m: re.Match) -> str:                       # "sug- gests", "sug - gests"
        a, b = m.group(1), m.group(2)
        return a + b if words[(a + b).lower()] and b not in ("and", "or", "to") else m.group()

    return re.sub(r"\b([A-Za-z]+) ?- +([a-z]+)\b", loose, text)


# --------------------------------------------------------------------------- #
# section detection
# --------------------------------------------------------------------------- #

def line_offsets(text: str):
    pos = 0
    for line in text.split("\n"):
        yield pos, line
        pos += len(line) + 1


def bare(line: str) -> tuple[str, bool]:
    """(heading text without its number, was it numbered)"""
    s = " ".join(line.split())
    m = NUMBERING_RE.match(s)
    return (s[m.end():], True) if m else (s, False)


def looks_like_references(text: str, at: int) -> bool:
    chunk = text[at:at + 3000]
    return len(re.findall(r"\b(?:19|20)\d\d[a-z]?\b", chunk)) >= max(3, len(chunk) * 4 // 1000)


def detect(text: str, marks: dict[str, int]) -> tuple[dict[str, int], list[tuple[int, str]], list[str]]:
    """Return (section starts, back-matter starts, notes)."""
    hits: dict[str, list[tuple[int, bool, bool]]] = {s: [] for s in BODY_SECTIONS}
    site: list[int] = []
    prev = ""
    for pos, line in line_offsets(text):
        if not line.strip():
            continue
        before, prev = prev, line.strip()
        if len(line) > 80:
            continue
        s, numbered = bare(line)
        if not s[:1].isupper():
            continue
        for sid, rx in HEADINGS.items():
            if rx.fullmatch(s):
                # "... are discussed in | Materials and Methods" is a wrapped sentence
                wrapped = bool(re.search(r"(?:[a-z]|,|\band)$", before)) and len(before) > 40
                hits[sid].append((pos, numbered, wrapped))
        if SITE_RE.fullmatch(s):
            site.append(pos)

    notes: list[str] = []
    starts = dict(marks)
    # When the paper numbers its headings, an unnumbered match is a table cell.
    if sum(any(h[1] for h in hs) for hs in hits.values()) >= 3:
        hits = {k: [x for x in v if x[1]] or v for k, v in hits.items()}
    hits = {k: [x for x in v if not x[2]] or v for k, v in hits.items()}

    def first(sid: str, after: int) -> int | None:
        return next((h[0] for h in hits[sid] if h[0] > after), None)

    def put(sid: str, after: int) -> None:
        if sid in starts:
            return
        p = first(sid, after)
        if p is not None:
            starts[sid] = p
            n = sum(1 for h in hits[sid] if h[0] > after)
            if n > 1:
                notes.append(f"{sid}: {n} heading matches, used the first at offset {p}")

    put("I", -1)
    base = starts.get("I", -1)
    put("R", base)
    put("M", base)
    put("D", starts.get("R", base))
    put("C", max(starts.get("R", base), starts.get("D", base)))
    if "M" in starts and "M" not in marks:
        nxt = min((v for k, v in starts.items() if k != "I" and v > base), default=None)
        early = [p for p in site if base < p < starts["M"]]
        if early and nxt == starts["M"]:
            starts["M"] = early[0]
            notes.append("M: starts at the site description printed before the Methods heading")
    for sid in BODY_SECTIONS:
        if sid not in starts:
            optional = sid in ("D", "C")
            notes.append(f"{sid} ({SECTION_NAMES[sid]}): " + ("not present" if optional else "NOT FOUND"))
    if "R" in starts and "D" not in starts:
        title = bare(text[starts["R"]:].split("\n", 1)[0])[0]
        notes.append("R and D are fused" if re.search("discussion|interpretation", title, re.I)
                     else "R has no Discussion heading after it: CHECK that this is what the paper does")

    # Back matter runs from its heading to the next section, if one follows
    # (Nature prints Methods after the references).
    back: list[tuple[int, str]] = []
    others = [v for k, v in starts.items() if k != "M"]
    floor = max(others) if others else 0
    for pos, line in line_offsets(text):
        if pos <= floor or pos in starts.values():
            continue
        s, _ = bare(line)
        if not s[:1].isupper():
            continue
        if REFS_RE.fullmatch(s) and looks_like_references(text, pos):
            back.append((pos, "References"))
        elif (len(s) < 80 and BACK_LINE_RE.fullmatch(s)) or BACK_RUNIN_RE.match(s):
            back.append((pos, s[:40]))
    return starts, back, notes


def parse_marks(spec: str, text: str) -> tuple[dict[str, int], list[str]]:
    """'I=first words;R=3. Evaluating' -> offsets. A mark must identify one place:
    a whole line first, then the start of a line, then anywhere. 'TEXT#2' picks the
    second match. Detection still finds the sections that are not marked."""
    starts, notes = {}, []
    # a comma inside the marked text is text; a separator is followed by "ID="
    for pair in filter(None, (p.strip() for p in re.split(r"[;,]\s*(?=[AIMRDC]\s*=)", spec))):
        if "=" not in pair:
            sys.exit(f"prep.py: bad --marks entry {pair!r}; expected ID=heading text")
        sid, needle = (p.strip() for p in pair.split("=", 1))
        if sid not in BODY_SECTIONS:
            sys.exit(f"prep.py: unknown section id {sid!r}; use one of {BODY_SECTIONS}")
        nth = re.search(r"#(\d+)$", needle)
        if nth:
            needle = needle[:nth.start()].strip()
        body = r"\s+".join(map(re.escape, needle.split()))
        for pat in (rf"^[ \t]*{body}[ \t]*$", rf"^[ \t]*{body}", body):
            found = [m.start() for m in re.finditer(pat, text, re.M)]
            if found:
                break
        if not found:
            sys.exit(f"prep.py: --marks text not found: {needle!r}")
        if nth and not 1 <= int(nth.group(1)) <= len(found):
            sys.exit(f"prep.py: {needle!r} has {len(found)} match(es), not {nth.group(1)}")
        if len(found) > 1 and not nth:
            print(f"STOP: --marks {sid}={needle!r} matches {len(found)} places. "
                  f"Add #1, #2 ... or use a longer text:")
            for i, p in enumerate(found[:12], 1):
                print(f"   #{i}  offset {p:,}: ...{' '.join(text[max(0, p - 30):p + 60].split())}...")
            sys.exit(2)
        starts[sid] = found[int(nth.group(1)) - 1 if nth else 0]
        notes.append(f"{sid}: manual mark at offset {starts[sid]} ({needle!r})")
    return starts, notes


def slice_sections(text: str, starts: dict[str, int], back: list[tuple[int, str]]) -> dict[str, str]:
    cuts = sorted([(v, k) for k, v in starts.items()] + [(p, None) for p, _ in back],
                  key=lambda c: c[0])
    out: dict[str, str] = {}
    if starts.get("I", 0) > 0:
        out["A"] = text[:starts["I"]].strip()
    for i, (off, sid) in enumerate(cuts):
        if sid:
            end = cuts[i + 1][0] if i + 1 < len(cuts) else len(text)
            out[sid] = text[off:end].strip()
    return out


# --------------------------------------------------------------------------- #
# measurement (delegated to quant_check so numbers never diverge)
# --------------------------------------------------------------------------- #

def run_profile(files: list[Path]) -> list[dict]:
    script = Path(__file__).with_name("quant_check.py")
    if not script.exists():
        return []
    try:
        res = subprocess.run(
            [sys.executable, str(script), "profile", *[str(f) for f in files]],
            capture_output=True, text=True, encoding="utf-8", timeout=300,
        )
    except Exception as exc:                                   # pragma: no cover
        print(f"  ! quant_check profile failed: {exc}", file=sys.stderr)
        return []
    if res.returncode != 0:
        print(f"  ! quant_check profile exited {res.returncode}", file=sys.stderr)
        return []
    lines = [l for l in res.stdout.splitlines() if l.strip()]
    if len(lines) < 2:
        return []
    hdr = lines[0].split("\t")
    rows = []
    for l in lines[1:]:
        cells = l.split("\t")
        if len(cells) == len(hdr):
            rows.append(dict(zip(hdr, cells)))
    return rows



# --------------------------------------------------------------------------- #

def show_headings(body: str) -> None:
    lines = [" ".join(l.split()) for l in body.split("\n")]
    numbered = [l for l in lines if re.match(r"^\d+\.?\s+[A-Z][a-z]", l) and len(l) < 80
                and not re.search(r"\b(?:19|20)\d\d\b|,.*,", l)]
    if len(numbered) >= 3:
        print("      Numbered headings found in the body:")
        found = numbered
    else:
        print("      No numbered headings. Short heading-like lines (first 40):")
        found = [l for l in lines if 4 < len(l) < 60 and re.match(r"^[A-Z][A-Za-z]", l)
                 and not re.search(r"[0-9=(),;:]|\.$", l)]
    for l in list(dict.fromkeys(found))[:40]:
        print(f"        {l}")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Stage 0: normalize a paper and split it into fixed section files.")
    ap.add_argument("source", help="paper PDF (or a plain .txt)")
    ap.add_argument("--slug", required=True,
                    help="ASCII lowercase-hyphen paper id, e.g. kim-2015-nitrate-iso")
    ap.add_argument("--out", required=True,
                    help="corpus root; the paper lands in <out>/papers/<slug>/")
    ap.add_argument("--marks", default=None,
                    help="starts of the sections detection missed, separated by ';', "
                         "e.g. 'I=Nitrate is the most;R=3. Evaluating'")
    ap.add_argument("--dry-run", action="store_true", help="detect and report; write nothing")
    ap.add_argument("--force", action="store_true", help="overwrite an existing paper folder")
    args = ap.parse_args()

    src = Path(args.source)
    if not src.exists():
        sys.exit(f"prep.py: source not found: {src}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.slug):
        sys.exit(f"prep.py: slug must be ASCII lowercase-hyphen, got {args.slug!r}")
    dest = Path(args.out) / "papers" / args.slug
    if dest.exists() and not args.force and not args.dry_run:
        sys.exit(f"prep.py: {dest} already exists; pass --force to overwrite")

    print(f"# prep.py v{__version__}")
    print(f"source : {src}")
    if src.suffix.lower() == ".pdf":
        pages, ext = read_pdf(src)
        raw = "\n".join(pages)
        print(f"read   : {len(raw):,} chars, {len(pages)} pages, with {ext['used']}"
              f"  (damage: {', '.join(f'{k} {v:.1%}' for k, v in ext['damage'].items())})")
        if len(raw) < 200 * len(pages):
            sys.exit("STOP: almost no text layer. This looks like a scanned PDF; "
                     "its style cannot be read from images.")
        if not looks_korean(raw) and (ext["function_words_per_1000_letters"] < 25
                                      or ext["broken_words"] > 0.02):
            print("STOP: the best text is still damaged (words glued together or broken).")
            print("      Every count would be wrong. Install another extractor and run again:")
            print(f'        "{sys.executable}" -m pip install pypdfium2')
            print("      or give the paper as a .txt file.")
            sys.exit(3)
        pages, furniture = drop_page_furniture(pages)
    else:
        raw = src.read_text(encoding="utf-8", errors="replace")
        pages, furniture, ext = [raw], [], {"used": "text file"}
    lig = sum(1 for ch in raw if 0xFB00 <= ord(ch) <= 0xFB06)
    text = dehyphenate(normalize("\n".join(pages)))
    print(f"clean  : {len(text):,} chars; {lig} ligatures folded; "
          f"{len(furniture)} running header/footer line(s) removed")
    for f in furniture[:6]:
        print(f"           {f[:90]}")

    marks, notes = parse_marks(args.marks, text) if args.marks else ({}, [])
    starts, back, more = detect(text, marks)
    notes += more

    print("sections, in the order printed:")
    for sid, off in sorted(starts.items(), key=lambda kv: kv[1]):
        line = " ".join(text[off:].split("\n", 1)[0].split())[:60]
        print(f"  {sid}  {SECTION_NAMES[sid]:<13} offset {off:>7,}  \u00ab{line}\u00bb")
    for n in notes:
        print(f"  \u00b7 {n}")
    if back:
        print(f"  \u00b7 back matter removed from {back[0][1]!r} on"
              + (", up to the next section" if max(starts.values(), default=0) > back[0][0] else ""))
    else:
        print("  \u00b7 no reference list or other back matter found: CHECK the end of the last section")

    missing = [s for s in ("I", "M", "R") if s not in starts]
    if missing:
        print()
        print(f"STOP: required section(s) not found: {', '.join(missing)}")
        show_headings(text[:back[0][0]] if back else text)
        print()
        print("      Mark only what is missing. For an introduction without a heading, give its")
        print("      first words:  --marks \"I=Nitrate is the most;R=3. Evaluating\"")
        sys.exit(2)

    chunks = slice_sections(text, starts, back)
    order = [s for s, _ in sorted(starts.items(), key=lambda kv: kv[1])]
    if "A" in chunks:
        order.insert(0, "A")
    small = [s for s in order if s != "A" and len(chunks[s]) < 800]
    if small:
        print(f"  ! very short section(s): {', '.join(small)}. CHECK the split")
    body = "\n\n".join(chunks[s] for s in order)

    if args.dry_run:
        print("\ndry run, nothing written. Section sizes would be:")
        for sid in order:
            print(f"  {sid}.txt  {len(chunks[sid]):>7,} chars   ends: "
                  f"...{' '.join(chunks[sid].split())[-60:]}")
        return

    (dest / "sections").mkdir(parents=True, exist_ok=True)
    for stale in (dest / "sections").glob("?.txt"):
        stale.unlink()
    shutil.copy2(src, dest / f"source{src.suffix.lower()}")
    (dest / "body.txt").write_text(body, encoding="utf-8")
    section_files = []
    for sid in order:
        p = dest / "sections" / f"{sid}.txt"
        p.write_text(chunks[sid], encoding="utf-8")
        section_files.append(p)
    profile_rows = run_profile(section_files)

    # ------------------------------------------------------------------ #
    # manifest.json — the corpus entry point.
    #
    # prep.py fills every deterministic field and leaves the
    # judgment fields as null; the lenses fill the nulls.  A manifest that still
    # contains null after extraction is an incomplete extraction, and that is
    # exactly the check we want to be cheap.
    # ------------------------------------------------------------------ #
    by_file = {Path(r["file"]).name: r for r in profile_rows}

    def measured(sid: str):
        r = by_file.get(f"{sid}.txt")
        if not r:
            return None
        return {
            "tokens": int(r["tokens"]),
            "sentences": int(r["sentences"]),
            "avg_sent_len": float(r["avg_sent_len"]),
            "hedges_per_1k": float(r["hedges_per_1k"]),
            "passive_per_1k": float(r["passive_per_1k"]),
        }

    manifest = {
        "schema": "metasci-corpus/manifest",
        "schema_version": "1.2.0",
        "slug": args.slug,

        "paper": {                      # filled by the lenses from the front matter
            "title": None, "authors": None, "journal": None,
            "year": None, "doi": None,
        },

        "prep": {
            "prep_version": __version__,
            "source_file": src.name,
            "source_chars_raw": len(raw),
            "ligatures_folded": lig,
            "extractor": ext,
            "page_furniture_removed": furniture,
            "back_matter_cut_at": back[0][1] if back else None,
            "body_chars": len(body),
            "front_matter_chars": len(chunks.get("A", "")),
            "section_scheme": "".join(s for s in BODY_SECTIONS if s in chunks),
            "section_order": order,
            "detection_notes": notes,
        },

        "files": {
            "body": "body.txt",
            "sections": {s: f"sections/{s}.txt"
                         for s in SECTION_ORDER if s in chunks},
            "numbered": "numbered.txt",
            "logic": "logic.md",
            "style_vocab": "style-vocab.md",
            "wordlist": "wordlist.tsv",
            "phrases": "phrases.tsv",
            "phrase_functions": "phrase-functions.tsv",
            "glossary": "glossary.md",
            "card": "card.md",
            "anchors": "anchors.txt",
        },

        "measured": {
            "source": "sections/*.txt",
            "warning": ("Never use body.txt for a band: it includes the front "
                        "matter (A), which is a different genre. Compare a draft "
                        "section against its own section row."),
            "sections": {s: measured(s)
                         for s in SECTION_ORDER if s in chunks},
        },

        # ---- filled by the lenses -------------------------------------- #
        "frames": {
            "total": None, "recurrent": None, "singleton": None,
            "uncategorized_rate": None,
            "rule": ("Imitate the frame TYPE and its position; never copy the "
                     "anchor WORDING."),
        },
        "vocabulary": {
            "reporting_verbs": None,     # {lemma: {total, by_section, reserved_for}}
            "modality_workhorse": None,  # e.g. "can be (21), not may (9)"
            "connectives": None,
            "bundles": None,             # {total, non_topic, functions: {research, text, participant}, stance: [...]}
        },
        "glossary": None,                # Lens T: {terms, by_type} — or {"run": false} when skipped
        "red_flags": None,               # list of absent patterns to strip from a draft
        "distinctive_moves": None,       # 1-3 notable moves
        "provenance": {
            "extracted_at": None,
            "quant_check_version": None,
            "verbatim_errors_caught": None,
            "notes": None,
        },
    }
    (dest / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    print()
    print(f"written to {dest}")
    print(f"  body.txt              {len(body):,} chars")
    for sid in SECTION_ORDER:
        if sid in chunks:
            print(f"  sections/{sid}.txt        {len(chunks[sid]):,} chars")
    pending = [k for k in ("paper", "frames", "vocabulary", "glossary", "red_flags",
                           "distinctive_moves", "provenance")
               if manifest[k] is None
               or (isinstance(manifest[k], dict)
                   and all(v is None for v in manifest[k].values()))]
    print(f"  manifest.json         scheme={manifest['prep']['section_scheme']}"
          + (f", measured {len(profile_rows)} files" if profile_rows else ", profile NOT run"))
    if not profile_rows:
        print("  ! quant_check profile produced no rows — the manifest's measured"
              " bands must be filled in by hand.")
    print()
    print("next: number.py, then the lenses, then fill these manifest fields (currently null):")
    print(f"  {', '.join(pending)}")
    print("a manifest that still contains null is an incomplete extraction.")


if __name__ == "__main__":
    main()
