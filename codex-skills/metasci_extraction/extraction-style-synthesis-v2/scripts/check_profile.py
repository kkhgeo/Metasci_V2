#!/usr/bin/env python3
"""check_profile.py: check a profile against the tables and the section text.

    python3 check_profile.py <corpus-root>            style_profile.md and every profile/<S>.md
    python3 check_profile.py <corpus-root> D RD       the named sections
    add --extraction-style <dir> when extraction-style-v2 is not beside this skill

A profile is prose written by a reader. This script recomputes the claims it can
recognise:

  tables     Tables: <id>                       the profile was written on these tables
  template   `...` (<paper> P#-S#[, CODE])      the template of that frame row
  address    <paper> P#-S#                      the frame row exists
  code       J1 <name>: 8 of 9[, 11 frames]     papers and frames with that code
  family     **J, ... 9 of 9**, 39 frames       papers and frames in that family
  word       `however` ... 6 of 9               papers that use a word or a 2-4-word phrase
  zero       `might`: 0 in 5 of 9               papers that do not use it

Words and zeros are recounted from sections/*.txt, so a phrase too rare for the
tables is checked as well. The denominator must be the papers that have the section.
A smaller one is accepted when the line names a venue with that many papers.

  DIFF       the claim and the count disagree
  UNCHECKED  a line has "k of n" that no rule above could test (an architecture count,
             a subset). Read it against the papers.

Writes synthesis/profile/check.json. Exit 0 when there is no DIFF, 1 otherwise.
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synthesize as sy  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ADDR = r"P\d+-S\d+"
OF = r"(\d+)\s*(?:of|/)\s*(?:the\s+)?(\d+)\b"
ANY_COUNT = re.compile(r"\b\d+ of (?:the )?\d+\b")


def table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


def norm(s: str) -> str:
    return " ".join(s.replace("\\|", "|").split()).strip("`\"“” ")


class Corpus:
    def __init__(self, root: Path, ext: str | None):
        self.syn = root / "synthesis"
        if not (self.syn / "synthesis.json").exists():
            sys.exit(f"check_profile.py: {self.syn} has no tables. Run synthesize.py first.")
        self.meta = json.loads((self.syn / "synthesis.json").read_text(encoding="utf-8"))
        if "tables_id" not in self.meta:
            sys.exit("check_profile.py: the tables come from an older synthesize.py. Rebuild them.")
        now = {p["slug"]: sy.paper_fingerprint(root / "papers" / p["slug"])
               for p in self.meta["papers"] if (root / "papers" / p["slug"]).is_dir()}
        if sy.tables_id(now) != self.meta["tables_id"]:
            sys.exit("check_profile.py: the papers changed after the tables were built. "
                     "Run synthesize.py again.")
        _c, self.phrases, _qc, _wl = sy.load_extraction_scripts(ext)
        self.papers = sy.find_papers(root, [p["slug"] for p in self.meta["papers"]])
        self.frames = table(self.syn / "frames.tsv")
        self.addresses = {(r["paper"], r["src"]) for r in self.frames}
        ids = sorted((p.short for p in self.papers), key=len, reverse=True)
        self.paper_re = "(?:" + "|".join(map(re.escape, ids)) + ")"
        self.runs = {(p.short, sid): list(self.phrases.segments(text))
                     for p in self.papers for sid, text in p.texts.items()}

    def users(self, item: str, sec: str | None) -> set[str]:
        """Papers that use a word or phrase in a section, or anywhere in the body."""
        words = tuple(item.lower().split())
        k = len(words)
        return {paper for (paper, sid), runs in self.runs.items()
                if sec in (None, sid)
                and any(tuple(run[j:j + k]) == words
                        for run in runs for j in range(len(run) - k + 1))}


def check(c: Corpus, path: Path, sec: str | None) -> dict:
    """sec None means the entry file, whose denominators are the papers of the corpus."""
    text = path.read_text(encoding="utf-8")
    frames = [r for r in c.frames if sec in (None, r["section"]) and r["section"] != "A"]
    by_addr = collections.defaultdict(list)
    groups: dict[str, dict] = {"code": collections.defaultdict(list),
                               "family": collections.defaultdict(list)}
    for r in frames:
        by_addr[(r["paper"], r["src"])].append(r)
        groups["code"][r["code"]].append(r["paper"])
        groups["family"][r["family"]].append(r["paper"])
    have = {p.short for p in c.papers if sec is None or sec in p.texts}
    framed = {r["paper"] for r in frames}
    ok, out, unchecked = 0, [], []

    def report(kind, good, line_no, msg=""):
        nonlocal ok
        if good:
            ok += 1
        else:
            out.append(f"  DIFF {kind:8} L{line_no}: {msg}")

    def scope(n, everyone, line):
        """The papers a denominator stands for: everyone, or those of a venue the line
        names. None when the text does not say, 'wrong' when no reading can hold."""
        if n == len(everyone):
            return everyone
        if n > len(everyone):
            return "wrong"
        for v in {p.venue for p in c.papers}:
            those = {p.short for p in c.papers if p.venue == v} & everyone
            if v.casefold() in line.casefold() and len(those) == n:
                return those
        return None

    m = sy.TABLES_ID_RE.search(text)
    report("tables", bool(m) and m.group(1) == c.meta["tables_id"], 1,
           f"must say 'Tables: {c.meta['tables_id']}'; "
           + (f"says {m.group(1)}, so it was written on other tables" if m else "says nothing"))

    for i, line in enumerate(text.splitlines(), 1):
        tested: list[tuple[int, int]] = []       # spans of the counts a rule has read
        for m in re.finditer(rf"`([^`]+)`\s*\(({c.paper_re})\s+({ADDR})"
                             r"(?:,\s*([A-LZ]\d{0,2})(?![\w-]))?", line):
            tpl, paper, addr, code = m.groups()
            if "[" not in tpl:                   # a quoted word, not a template
                continue
            rows = by_addr.get((paper, addr), [])
            if not rows:
                report("template", False, i, f"{paper} {addr}: no frame row in this section")
            elif not any(norm(r["template"]) == norm(tpl) for r in rows):
                report("template", False, i, f"{paper} {addr}: text differs from frames.tsv")
            else:
                report("template", not code or any(r["code"] == code for r in rows), i,
                       f"{paper} {addr}: code {code}, but the table has {rows[0]['code']}")
        for m in re.finditer(rf"(?<![\w-])([\w-]+)\s+({ADDR})\b", line):
            if m.group(1) in {p.short for p in c.papers}:
                report("address", (m.group(1), m.group(2)) in c.addresses, i,
                       f"{m.group(1)} {m.group(2)}: not in frames.tsv")
            elif re.search(r"\d{4}", m.group(1)):
                report("address", False, i, f"{m.group(1)}: no paper has this id")

        for kind, pattern in (
                ("code", rf"(?<![\w-])([A-L]\d{{1,2}})\b(?:\s+[A-Z][\w-]*(?:\s+[\w-]+){{0,3}})?"
                         rf":\s*{OF}(?:,\s*(\d+) frames?)?"),
                ("family", rf"\*\*([A-LZ]),[^*]*?{OF}\*\*(?:,\s*(\d+) frames?)?")):
            for m in re.finditer(pattern, line):
                name, k, n, fr = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
                who = scope(n, framed, line)
                if who is None:
                    continue
                tested.append(m.span())
                if who == "wrong":
                    report(kind, False, i, f"{name}: {k} of {n}, but only {len(framed)} papers "
                                           "have catalogued frames here")
                    continue
                hits = [p for p in groups[kind][name] if p in who]
                report(kind, len(set(hits)) == k and (fr is None or len(hits) == int(fr)), i,
                       f"{name}: profile {k} of {n}" + (f", {fr} frames" if fr else "")
                       + f"; table {len(set(hits))} of {len(who)}, {len(hits)} frames")

        for m in re.finditer(rf"(?<!with )`([A-Za-z][A-Za-z' -]*)`([^`\d]{{0,40}}?)(0 in )?{OF}", line):
            w, zero = m.group(1).strip(), bool(m.group(3))
            k, n = int(m.group(4)), int(m.group(5))
            if len(w.split()) > 4:
                continue
            who = scope(n, have, line)
            if who is None:
                continue
            tested.append(m.span())
            if who == "wrong":
                report("word", False, i, f"`{w}`: {k} of {n}, but only {len(have)} papers "
                                         "have this section")
                continue
            whole = sec is None or "body sections" in re.split(r"[`;]", line[m.end():])[0]
            used = len(c.users(w, None if whole else sec) & who)
            real = len(who) - used if zero else used
            report("zero" if zero else "word", real == k, i,
                   f"`{w}`: profile {'zero in ' if zero else ''}{k} of {n}; counted {real}")

        if any(not any(a <= m.start() and m.end() <= b for a, b in tested)
               for m in ANY_COUNT.finditer(line)):
            unchecked.append(i)

    print(f"{path.name}  papers {len(have)}  checked {ok + len(out)}  OK {ok}  DIFF {len(out)}")
    for ln in out:
        print(ln)
    if unchecked:
        print(f"  UNCHECKED counts on {len(unchecked)} line(s): "
              + ", ".join(f"L{x}" for x in unchecked))
    return {"papers": len(have), "claims_checked": ok + len(out), "ok": ok,
            "diff": len(out), "unchecked_lines": unchecked}


def main() -> None:
    ap = argparse.ArgumentParser(description="Check a corpus profile against its tables.")
    ap.add_argument("corpus")
    ap.add_argument("sections", nargs="*")
    ap.add_argument("--extraction-style", dest="ext")
    a = ap.parse_args()
    root = Path(a.corpus)
    c = Corpus(root, a.ext)
    folder = c.syn / "profile"
    files = [(folder / f"{s}.md", s) for s in
             (a.sections or sorted(p.stem for p in folder.glob("*.md")))]
    if not a.sections and (root / "style_profile.md").exists():
        files.append((root / "style_profile.md", None))
    if not files:
        sys.exit(f"check_profile.py: no profile files in {folder}")
    for f, s in files:
        if not f.exists():
            sys.exit(f"check_profile.py: {f} not found")
        if s and s not in sy.SYN_SECTIONS:
            sys.exit(f"check_profile.py: {f.name} is not named after a section")
    log = folder / "check.json"
    record = {"checked_on": datetime.date.today().isoformat(), "tables_id": c.meta["tables_id"],
              "files": {}}
    if a.sections and log.exists():              # keep the results of the other sections
        old = json.loads(log.read_text(encoding="utf-8"))
        if old.get("tables_id") == c.meta["tables_id"]:
            record["files"] = old["files"]
    for f, s in files:
        record["files"][f.name] = check(c, f, s)
    folder.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    sys.exit(1 if any(record["files"][f.name]["diff"] for f, _s in files) else 0)


if __name__ == "__main__":
    main()
