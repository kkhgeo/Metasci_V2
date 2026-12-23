#!/usr/bin/env python3
"""knowledge.py: page text for an extraction, and a check of what was extracted.

    python3 knowledge.py text paper.pdf --out paper.txt     the text, page by page
    python3 knowledge.py check Knowledge_topic               check every file, write index.md
    python3 knowledge.py check Knowledge_topic Kim2023.md    check one file, write index.md

`check` reads the tables of each knowledge file and the PDF the file names, and reports:

  quote      the quotation is not in the PDF, or is on another page
  number     the claim holds a number that its quotation does not
  reference  the cited author and year are not in the PDF or not in the file's reference
             lists; a row under Own Findings that cites somebody else
  empty      a row without a quotation, page, or reference
  duplicate  two files for one paper

Quotations are compared by letters and digits only, so line breaks, hyphens, and words
the PDF glued together do not matter. Use "…" where the quotation skips something.
Counts in index.md are taken from the tables. Whether a claim says what its quotation
says is for a reader to judge; this script cannot see it.

Exit 0 when nothing is reported, 1 otherwise. Needs pypdfium2 or pypdf.
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
import unicodedata
from pathlib import Path

__version__ = "1.0.0"

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CATEGORIES = ["Own Findings", "Theoretical Foundations", "Empirical Precedents",
              "Methodological Heritage", "Contextual Knowledge", "Critical Discourse"]
MARK = "<!-- written by knowledge.py; changes below are lost -->"


def pdf_pages(path: Path) -> list[str]:
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(path))
        return [doc[i].get_textpage().get_text_range().replace("\ufffe", "-") for i in range(len(doc))]
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(str(path)).pages]
    except ImportError:
        sys.exit("knowledge.py: install a PDF reader first: pip install pypdfium2")


def key(text: str) -> str:
    """Letters and digits only, one form for ligatures, superscripts, and accents."""
    text = unicodedata.normalize("NFKD", text).casefold()
    return "".join(ch for ch in text if ch.isalnum())


def plain(cell: str) -> str:
    return re.sub(r"[*_`]", "", cell.replace("\\|", "|")).strip()


NUMBER = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)*")


def numbers(text: str) -> set[str]:
    out = set()
    for n in NUMBER.findall(unicodedata.normalize("NFKC", text)):
        n = re.sub(r",(?=\d{3}\b)", "", n)
        out.add(re.sub(r"(\.\d*?)0+$", r"\1", n).rstrip(".") if "." in n else n)
    return out


AUTHOR_YEAR = re.compile(r"([^\W\d_][\w’'\- ]*?)(?:\s+et al\.?|,?\s*(?:&|and)\s+[^\d(]+?)?,?\s*\(?((?:1[89]|20)\d\d)[a-z]?")


def cited(reference: str) -> list[tuple[str, str]]:
    """(first author, year) for each source in a cell such as 'Kim et al., 2015; Lee & Park, 2018'.

    The year is 'n.d.' for an undated source and '' when the cell gives none."""
    out = []
    for part in filter(None, map(str.strip, reference.split(";"))):
        m = AUTHOR_YEAR.search(part)
        if m:
            out.append((m.group(1).strip(), m.group(2)))
        else:
            out.append((re.split(r",| et al| & |\(", part)[0].strip(), "n.d." if "n.d." in part else ""))
    return out


class Knowledge:
    def __init__(self, path: Path):
        self.path = path
        text = path.read_text(encoding="utf-8")
        self.info = {m[0].lower(): m[1].strip() for m in
                     re.findall(r"^- \*\*([^*]+)\*\*:[ \t]*(.*)$", text, re.M)}
        self.rows: list[dict] = []
        self.references = ""
        section, header, in_refs = None, None, False
        for no, line in enumerate(text.splitlines(), 1):
            if line.startswith("#"):
                title = key(line)
                section = next((c for c in CATEGORIES if key(c) in title), None)
                header, in_refs = None, title.endswith("references")
                continue
            if in_refs:
                self.references += line + "\n"
            if not line.lstrip().startswith("|") or section is None:
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if header is None:
                header = [key(c) for c in cells]
            elif not set("".join(cells)) <= set("-: "):
                get = {h: plain(c) for h, c in zip(header, cells)}
                self.rows.append({"line": no, "category": section,
                                  "claim": get.get("knowledgeclaim", ""), "quote": get.get("quote", ""),
                                  "reference": get.get("referenceapa", ""), "page": get.get("page", "")})
        self.old = not any("quote" in key(x) for x in text.splitlines() if x.lstrip().startswith("|"))

    def pdf(self) -> Path | None:
        name = plain(self.info.get("pdf", ""))
        for base in (self.path.parent, Path("/")):
            if name and (base / name).is_file():
                return base / name
        return None


def check(k: Knowledge) -> list[str]:
    pdf = k.pdf()
    if pdf is None:
        return [f"PDF not found: '{k.info.get('pdf', '')}' (give its path from the folder of this file)"]
    text = pdf_pages(pdf)
    words = re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKD", " ".join(text)).casefold())
    pages = [key(p) for p in text]
    whole = "".join(pages)
    if len(whole) < 1000:
        return [f"{pdf.name} has no readable text (a scan?); nothing could be checked"]
    out = []
    own = cited(f"{k.info.get('authors', '').split(',')[0]}, {k.info.get('year', '')}")
    refs = [key(line) for line in k.references.splitlines()]
    for r in k.rows:
        where = f"L{r['line']} {r['category']}"
        missing = [x for x in ("claim", "quote", "reference", "page") if not r[x]]
        if missing:
            out.append(f"empty      {where}: no {', '.join(missing)}")
            continue
        parts = [key(x) for x in re.split(r"…|\.\.\.", r["quote"]) if key(x)]
        if sum(map(len, parts)) < 15:
            out.append(f"quote      {where}: too short to identify a passage")
        elif not all(x in whole for x in parts):
            out.append(f"quote      {where}: not in the PDF: \"{r['quote'][:80]}\"")
        else:
            m = re.search(r"\d+", r["page"])
            n = int(m.group()) if m else 0
            here = "".join(pages[max(n - 1, 0):n + 1]) if n else ""
            later = pages[n] if n < len(pages) and not re.search(r"\d\D+\d", r["page"]) else ""
            if not all(x in here for x in parts) or all(x in later for x in parts):
                real = [i for i, p in enumerate(pages, 1) if parts[0] in p]
                out.append(f"quote      {where}: page {r['page']} given, found on "
                           + (", ".join(map(str, real)) or "a page break"))
        extra = numbers(r["claim"]) - numbers(r["quote"])
        if extra:
            out.append(f"number     {where}: {', '.join(sorted(extra))} in the claim, not in the quotation")
        sources = cited(r["reference"])
        for author, year in sources:
            if not key(author) or not year:
                out.append(f"reference  {where}: no author and year in '{r['reference'][:60]}'")
                continue
            if r["category"] == "Own Findings":
                if own and (key(author), year) != (key(own[0][0]), own[0][1]):
                    out.append(f"reference  {where}: cites {author} {year}; this table is for the paper's own findings")
                continue
            digits = "" if year == "n.d." else year
            name = re.escape(key(author))
            # A short name such as Li is found inside other words, so it has to stand alone.
            if not (re.search(rf"\b{name}\b.{{0,2000}}?{digits}", words) if len(key(author)) < 5
                    else re.search(rf"{name}.{{0,1500}}?{digits}", whole)):
                out.append(f"reference  {where}: {author} {year} is not in the PDF")
            elif not any(key(author) in line and digits in line for line in refs):
                out.append(f"reference  {where}: {author} {year} is missing from the reference list of this file")
    return out


def index(folder: Path, files: list[Knowledge], states: dict[str, str]) -> None:
    rows = []
    for k in sorted(files, key=lambda k: k.path.name.casefold()):
        own = sum(r["category"] == "Own Findings" for r in k.rows)
        state = "old format" if k.old else states.get(k.path.name) or "not checked"
        first = k.info.get("authors", "").split(",")[0]
        cell = [first, k.info.get("year", ""), k.info.get("title", ""), k.info.get("journal", ""),
                k.info.get("keywords", ""), "" if k.old else own, "" if k.old else len(k.rows) - own,
                state, f"[link]({k.path.name})"]
        rows.append("| " + " | ".join(str(c).replace("|", "\\|") for c in cell) + " |")
    target = folder / "index.md"
    note = ""
    if target.exists() and MARK not in target.read_text(encoding="utf-8"):
        backup = folder / "index.old.md"
        if backup.exists():
            sys.exit("knowledge.py: index.md was not written by this script and index.old.md already "
                     "exists. Move one of them first.")
        target.rename(backup)
        note = "  (the earlier index is kept as index.old.md)"
    before = target.read_text(encoding="utf-8").split(MARK)[0] if target.exists() else \
        f"# Knowledge Index: {folder.name.removeprefix('Knowledge_')}\n\n"
    target.write_text(before + MARK + "\n\n| Author | Year | Title | Journal | Keywords | Own findings | "
                      "Cited claims | Check | File |\n|---|---|---|---|---|---|---|---|---|\n"
                      + "\n".join(rows) + f"\n\nPapers: {len(files)}\n", encoding="utf-8")
    print(f"index.md   {len(files)} paper(s){note}")


def run_check(folder: Path, names: list[str], write_index: bool = True) -> int:
    paths = sorted(p for p in folder.glob("*.md") if not p.name.startswith("index"))
    unknown = set(names) - {p.name for p in paths}
    if unknown or not paths:
        sys.exit(f"knowledge.py: not in {folder}: {', '.join(sorted(unknown)) or 'any knowledge file'}")
    files = [Knowledge(p) for p in paths]
    states: dict[str, str] = {}
    target = folder / "index.md"
    if names and target.exists():         # keep what was known of the files not checked now
        for m in re.finditer(r"\| ([^|]*) \| \[link\]\(([^)]*)\) \|", target.read_text(encoding="utf-8")):
            states[m[2]] = m[1]
    bad = 0
    for k in files:
        name = k.path.name
        if names and name not in names:
            continue
        if k.old:
            print(f"{name}  older format without quotations: not checked")
            continue
        found = check(k)
        states[name] = f"{len(found)} to correct" if found else "checked"
        bad += len(found)
        own = sum(r["category"] == "Own Findings" for r in k.rows)
        years = [int(y) for r in k.rows if r["category"] != "Own Findings" for _a, y in cited(r["reference"]) if y.isdigit()]
        print(f"{name}  own findings {own}, cited claims {len(k.rows) - own}"
              + (f", median year cited {statistics.median(years):.0f}" if years else "")
              + f", to correct {len(found)}")
        for c in CATEGORIES[1:]:
            print(f"  {c}: {sum(r['category'] == c for r in k.rows)}")
        for x in found:
            print("  " + x)
    seen: dict[str, str] = {}
    for k in files:
        ident = key(k.info.get("doi", "")) or key(k.info.get("title", ""))
        if ident and ident in seen:
            print(f"duplicate  {k.path.name} and {seen[ident]} are the same paper")
            bad += 1
        seen[ident] = k.path.name
    if write_index:
        index(folder, files, states)
    return 1 if bad else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    t = sub.add_parser("text")
    t.add_argument("pdf", type=Path)
    t.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("check")
    c.add_argument("folder", type=Path)
    c.add_argument("files", nargs="*")
    c.add_argument("--no-index", action="store_true", help="leave index.md alone (several agents at work)")
    a = ap.parse_args()
    if a.mode == "text":
        pages = pdf_pages(a.pdf)
        a.out.write_text("".join(f"=== page {i} ===\n{p.strip()}\n\n" for i, p in enumerate(pages, 1)),
                         encoding="utf-8")
        words = sum(len(p.split()) for p in pages)
        print(f"{a.out}  {len(pages)} pages, {words} words"
              + ("  WARNING: almost no text; the PDF may be a scan" if words < 100 * len(pages) else ""))
        return
    sys.exit(run_check(a.folder, a.files, not a.no_index))


if __name__ == "__main__":
    main()
