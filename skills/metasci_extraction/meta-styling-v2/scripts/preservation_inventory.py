#!/usr/bin/env python3
"""preservation_inventory.py: the mechanical half of the preservation check (meta-styling-v2 Gate 1).

Compares two prose-only files, the original and a revision. Every count of these must be equal:

  figure / table / equation   display-item references; panels, supplements and ranges
                              are expanded ("Fig. 1B–D" -> 1b, 1c, 1d)
  citation                    author-year keys ("smith et al:2020") or numeric bracket
                              keys ("[3–5]" -> 3, 4, 5), one per cited source
  number                      with sign, decimals, exponent, range, uncertainty, percent
  comparison                  <, >, ≤, ≥, ~ with the number they stand before; "less than",
                              "about" and the like count as the sign they stand for
  unit                        the unit after a number, and any compound unit; mg/L and
                              mg L−1 are one unit
  species                     oxidation states, ions and isotopes without a digit:
                              As(III), Fe(II), Na+, δD
  identifier                  letter-digit tokens: δ15N, NO3-N, Ca2+, PC1, 10th, A-02, 10⁻³
  term                        optional: technical terms from --terms and --glossary

and these are compared word by word, because a change may be style or may be substance:

  meaning                     negations, words of certainty, cause, direction and extent,
                              and numbers written as words. A changed count is a REVIEW row.

  exit 0  PASS     every count that must be equal is equal. REVIEW rows may remain, and each
                   one has to be settled in the sentence-by-sentence check (Gate 2)
  exit 1  FAIL     a count differs: an item was lost, added or changed
  exit 2  BLOCKED  the notation could not be identified reliably, or an input is unusable

PASS is mechanical. It does not see "A = 10, B = 20" become "A = 20, B = 10".
The screen shows only the rows that need attention. The file given by --output holds all.

Usage:
  python3 preservation_inventory.py --before 0-draft.prose.txt --after revision.txt \
      --citation-style author-year|numeric|none --output inventory.tsv \
      [--terms terms.txt] [--glossary <corpus>/papers/<slug>/glossary.md ...]

Version: 2.0.0 (2026-12-23). Standard library only.
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

SUP = "²³¹⁰-₟"          # superscript/subscript digits and signs
DASH = r"\-–−"                           # hyphen, en dash, minus sign (class-safe)
DASH_CHARS = "-–−"

# --- display-item references -------------------------------------------------------
REF_WORD = r"(?:Figures?|Figs?\.?|Tables?|Eqs?\.?|Equations?)"
NUM_ITEM = r"\(?S?\d+(?:\.\d+)?(?:\([A-Za-z]\)|[A-Za-z])?\)?"   # 2  S1  4A  2(a)  (2)  3.4
LET_ITEM = r"\([A-Za-z]\)|[A-Z](?![A-Za-z])|(?<=[" + DASH + r"])\s*[a-z](?![A-Za-z])"
ITEM = r"(?:" + NUM_ITEM + r"|" + LET_ITEM + r")"
CONN = r"\s*(?:[" + DASH + r"]|,|;?\s*and\b|&)\s*"
REF = re.compile(r"\b(" + REF_WORD + r")\s*(" + NUM_ITEM + r"(?:" + CONN + ITEM + r")*)", re.I)
REF_MARK = re.compile(r"\b" + REF_WORD + r"\b\s*\(?(?=S?\d)", re.I)
SINGULAR = {"figure", "fig", "fig.", "table", "eq", "eq.", "equation"}

# --- citations ---------------------------------------------------------------------
# A capitalised word that opens a sentence is not a surname ("In van Genuchten (1980)").
NOT_NAME = (r"(?!(?:In|The|By|From|As|See|At|On|To|Of|For|And|But|With|Both|After|Before|Since|While|"
            r"Although|Unlike|Like|Following|According|Using|Also|Here|Thus|However|Similarly|Data|"
            r"January|February|March|April|May|June|July|August|September|October|November|December"
            r")\b)")
PARTICLE = r"(?:[Vv]an|[Vv]on|[Dd]er?|[Dd]e[lna]|[Dd]a|[Dd]i|[Ll]a|[Ll]e|[Dd]u)"
WORD = NOT_NAME + r"[A-ZÀ-ÖØ-Þ][\w’'\-]+"
NAME = (r"(?:(?:\b" + PARTICLE + r"\s+){1,2}" + WORD
        + r"|" + WORD + r"(?:(?:\s+" + PARTICLE + r"){1,2}\s+" + WORD + r")?)")
AUTHOR = (r"(?:" + NAME + r"(?:,\s+" + NAME + r")+,?\s+(?:and|&)\s+" + NAME       # A, B, and C
          + r"|" + NAME + r"(?:\s+et\s+al\.?|\s+(?:and|&)\s+" + NAME + r")?)")
YEAR = r"(?:18|19|20|21)\d{2}[a-z]?"
# "2020a, b" cites two sources; the letter alone counts only after a lettered year.
YEARS = YEAR + r"(?:\s*,\s*" + YEAR + r"|(?<=[a-z])\s*,\s*[a-z](?![\w]))*"
CITE = re.compile(r"(?P<author>" + AUTHOR + r")(?:['’]s)?(?:\s*,\s*|\s*\(\s*)(?P<years>" + YEARS
                  + r")\s*\)?")

# --- numbers -----------------------------------------------------------------------
ATOM = r"[+\-−]?(?:\d{1,3}(?:,\d{3})+|\d+|\.\d+)(?:\.\d+)?(?:[eE][+\-−]?\d+)?"
NUMBER = re.compile(
    r"(?<![\w." + DASH + SUP + r"])" + ATOM
    + r"(?:\s*(?:×|x)\s*10\s*\^\s*[+\-−]?\d+)?"
    + r"(?:\s*(?:–|—|to|±|\+/-|-)\s*" + ATOM + r")*"      # ranges and chains: 2–5, 11–12–10
    + r"(?:\s*%)?(?![\w" + SUP + r"]|\.\d)")

TOKEN = re.compile(r"[^\s,;:()\[\]{}\"“”'’]+")


# --- units -------------------------------------------------------------------------
_U = (r"(?:[mµμunkcp]?g|[mµμnk]?mol|[mµμn]?eq|[mµμ]?[Ll]|lit(?:er|re)s?|[ckmµμn]?m|ha|[µμmn]?M|[µμm]?s|min|h|hr|hours?|d|days?|"
      r"weeks?|months?|yr|yrs|years?|k?a|Ma|[kMh]?Pa|m?bar|°C|°F|K|°|‰|‱|ppm|ppb|ppt|m?V|[kMm]?W|[kM]?J|Hz|"
      r"[mµμ]?S|TU|Bq|pmC|cfu|CFU|dyn|N|rpm|mesh)")
_EXP = r"(?:\^?[" + DASH + r"]?[1-4](?![\d.,]\d|\w)|⁻?[¹²³⁴])"
_PART = _U + r"(?:" + _EXP + r")?"
UNIT = _PART + r"(?:\s*/\s*" + _PART + r"|[ ·⋅]" + _U + r"[" + DASH + r"^⁻][" + DASH + r"]?[\d¹²³⁴]\d?)*"
UNIT_AFTER = re.compile(r"[ \u00a0\u202f-]?(" + UNIT + r")(?![\w" + SUP + r"/])")
UNIT_COMPOUND = re.compile(r"(?<![\w/])(" + _PART + r"(?:\s*/\s*" + _PART + r"|[ ·⋅]" + _U + r"[" + DASH
                           + r"^⁻][" + DASH + r"]?[\d¹²³⁴]\d?)+)(?![\w" + SUP + r"/])")
UNIT_NAMES = {"hour": "h", "hours": "h", "hr": "h", "day": "d", "days": "d", "week": "week", "weeks": "week",
              "month": "month", "months": "month", "yrs": "yr", "year": "yr", "years": "yr", "a": "yr",
              "l": "L", "ml": "mL", "µl": "µL", "liter": "L", "liters": "L", "litre": "L", "litres": "L"}


def unit_key(text):
    """mg/L, mg L-1, mg L−1 and mg·L⁻¹ all become 'mg L-1'."""
    s = text.translate(str.maketrans("⁰¹²³⁴⁻–−μ·⋅", "01234---µ  ")).replace("^", "")
    out = []
    for i, half in enumerate(re.split(r"\s*/\s*", s)):
        for part in half.split():
            m = re.fullmatch(r"(.*?)(-?\d)?", part)
            name, power = UNIT_NAMES.get(m[1], m[1]), int(m[2] or 1)
            power = -power if i else power
            out.append(name + ("" if power == 1 else str(power)))
    return " ".join(out[:1] + sorted(out[1:]))


# --- comparison signs and species without a digit ------------------------------------
COMPARISON = re.compile(r"(<=|>=|[<>≤≥≪≫~≈∼]|\b(?:less than|fewer than|more than|greater than|at least|at most|"
                        r"approximately|about|roughly|around|ca\.|circa)(?=\s))\s*(?=[+\-−]?\.?\d)", re.I)
SIGN = {"<=": "≤", ">=": "≥", "less than": "<", "fewer than": "<", "more than": ">", "greater than": ">",
        "at least": "≥", "at most": "≤", "approximately": "~", "about": "~", "roughly": "~", "around": "~",
        "ca.": "~", "circa": "~", "≈": "~", "∼": "~"}
SPECIES = re.compile(r"(?<![\w])(?:[A-Z][a-z]?\((?:0|I{1,3}|IV|VI{0,3})\)"                # As(III)
                     r"|(?:[A-Z][a-z]?){1,3}(?:[+⁺⁻−]|-(?=[\s,.;:)\]]|$))(?![\w])"           # Na+  Cl−
                     r"|[δΔ][A-Z][A-Za-z]?(?![\w]))", re.M)                                   # δD

# --- words whose change may change the meaning ---------------------------------------
NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "two three four five six seven eight nine ten eleven twelve".split(), 2)}
MEANING = {
    "negation": "no not never neither nor none without cannot can't n't",
    "certainty": "may might could can must should likely unlikely possibly probably perhaps potentially "
                 "presumably apparently clearly certainly definitely suggest* indicat* impl* appear* seem* "
                 "show* shown demonstrat* reveal* confirm* prov* establish* assum* hypothes* tend*",
    "cause": "because caus* due attribut* result* lead leads led driv* induc* trigger* therefore thus "
             "hence consequently affect* influenc* control* associat* correlat*",
    "direction": "increas* decreas* rise* rose risen fall falls fell declin* higher lower highest lowest "
                 "greater less more fewer above below positiv* negativ* before after",
    "extent": "all most some many few several only each every both always often sometimes rarely generally "
              "typically mainly mostly significant* insignificant* substantial* slight* strong* weak*",
}
MEANING_RE = {(group, item): re.compile(
    r"n['’]t\b" if item == "n't" else
    r"(?<![\w'’])" + re.escape(item.rstrip("*")).replace("'", "['’]") + (r"\w*" if item.endswith("*") else r"(?![\w'’])"),
    re.I) for group, items in MEANING.items() for item in items.split()}


def count_meaning(text):
    counts = Counter()
    for (group, item), pattern in MEANING_RE.items():
        n = len(pattern.findall(text))
        if n:       # negations count together: "not significant" and "no significant" are one
            counts[("meaning", "negation" if group == "negation" else group + ": " + item)] += n
    for word, digit in NUMBER_WORDS.items():
        n = len(re.findall(r"(?<![\w-])" + word + r"(?![\w])", text, re.I))
        if n:
            counts[("meaning", "number word: " + digit)] = n
    return counts


def normal(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"(?<=\d) ?to ?(?=[+\-−.\d])", "–", text).replace(" ", "")
    for ch in "–—−":
        text = text.replace(ch, "-")
    return text


def snippet(text, limit=80):
    """One-line, bounded excerpt for issue/note messages (keeps the TSV one row per line)."""
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit] + "…"


def has_digit(text):
    return any(ch.isdigit() for ch in text)


def expand_reference(word, body, issues):
    """Turn 'Fig. 1B–D', 'Figures 2–4', 'Eqs. (6) and (7)' into a list of identifiers."""
    kind = ("figure" if word.lower().startswith("fig") else
            "table" if word.lower().startswith("tab") else "equation")
    parts = re.split(r"(\s*(?:[" + DASH + r"]|,|;?\s*and\b|&)\s*)", body)
    items, last_num, last_conn = [], None, ""
    for i, part in enumerate(parts):
        if i % 2:                                       # a connector
            last_conn = "-" if re.search(r"[" + DASH + r"]", part) else ","
            continue
        raw = re.sub(r"[()]", "", part.strip())
        if not raw:
            continue
        m = re.fullmatch(r"(S?)(\d+(?:\.\d+)?)([A-Za-z]?)", raw, re.I)
        if m:
            prefix, num, panel = m[1].upper(), m[2], m[3].lower()
            if word.lower() in SINGULAR and items:
                issues.append("ambiguous singular reference followed by a numeric list: "
                              + snippet(word + " " + body))
            item = (prefix, num, panel)
        elif re.fullmatch(r"[A-Za-z]", raw) and last_num:
            item = (last_num[0], last_num[1], raw.lower())   # bare panel letter
        else:
            issues.append("unsupported reference item: " + snippet(word + " " + body))
            return kind, []
        if last_conn == "-" and items:
            items.extend(expand_range(items.pop(), item, issues, snippet(word + " " + body)))
        else:
            items.append(item)
        last_num = item
        last_conn = ""
    return kind, [p + n + l for p, n, l in items]


def expand_range(lo, hi, issues, text):
    if lo[0] != hi[0] or "." in lo[1] or "." in hi[1]:
        issues.append("unsupported reference range: " + text)
        return [lo, hi]
    if lo[1] == hi[1] and lo[2] and hi[2]:                     # 2a–c  1B–D
        a, b = ord(lo[2]), ord(hi[2])
        if b < a or b - a > 25:
            issues.append("unsupported panel range: " + text)
            return [lo, hi]
        return [(lo[0], lo[1], chr(c)) for c in range(a, b + 1)]
    if not lo[2] and not hi[2]:                                # 2–4
        a, b = int(lo[1]), int(hi[1])
        if b < a or b - a > 50:
            issues.append("unsupported reference range: " + text)
            return [lo, hi]
        return [(lo[0], str(n), "") for n in range(a, b + 1)]
    issues.append("unsupported reference range: " + text)
    return [lo, hi]


def add_citation(m, counts):
    author = re.sub(r"['’]s$", "", re.sub(r"\s+", " ", m["author"]))
    author = re.sub(r",? (?:and|&) ", " and ", author).lower().rstrip(".")
    base = ""
    for year in re.findall(YEAR + r"|(?<![\w])[a-z](?![\w])", m["years"]):
        base = year[:4] if year[0].isdigit() else base
        counts[("citation", author + ":" + (year if year[0].isdigit() else base + year))] += 1


def extract(text, style):
    counts, notes, issues, spans = Counter(), [], [], []
    text = text.replace("\x00", "")
    if not text.strip():
        issues.append("empty prose")
    if re.search(r"(?im)^\s*(?:applied:|---\s*$|```|\(unchanged from (?:the )?draft\))", text):
        issues.append("metadata, delimiter, code fence, or placeholder in prose input")

    def mask():
        chars = list(text)
        for start, end in spans:
            chars[start:end] = " " * (end - start)
        return "".join(chars)

    for m in REF.finditer(text):
        kind, idents = expand_reference(m[1], m[2], issues)
        for ident in idents:
            counts[(kind, ident.lower())] += 1
        spans.append(m.span())
    for m in REF_MARK.finditer(mask()):
        issues.append("unparsed reference near: " + snippet(text[m.start():m.start() + 30]))

    if style == "author-year":
        for m in CITE.finditer(mask()):
            add_citation(m, counts)
            spans.append(m.span())
        loose = re.findall(r"(?<![\w" + DASH + r"])" + YEAR + r"(?![\w" + DASH + r"])", mask())
        if loose:
            notes.append("years outside recognised citations, counted as numbers: "
                         + ", ".join(sorted(set(loose))))
        if re.search(r"\[\s*\d", mask()):
            issues.append("numeric bracket citation in author-year mode")
    elif style == "numeric":
        for m in re.finditer(r"\[([^\]]*)\]", mask()):
            if not re.fullmatch(r"\s*\d+(?:\s*(?:,|;|[" + DASH + r"])\s*\d+)*\s*", m[1]):
                # Brackets also hold concentrations ([NO3-]) and asides; what is inside
                # is counted as numbers and identifiers like the rest of the text.
                continue
            keys = []
            for part in re.split(r"[,;]", m[1]):
                nums = re.split(r"[" + DASH + r"]", part.strip())
                lo, hi = int(nums[0]), int(nums[-1])
                if len(nums) > 2 or hi < lo or hi - lo > 200:
                    issues.append("invalid numeric citation range: " + snippet(part))
                else:
                    keys.extend(range(lo, hi + 1))
            counts.update(("citation", str(key)) for key in keys)
            spans.append(m.span())
        named = list(CITE.finditer(mask()))
        numbered = any(k == "citation" for k, _ in counts) or re.search(
            r"\(\d{1,3}(?:\s*[,–-]\s*\d{1,3})*\)", text)
        if named and not numbered:
            issues.append("author-year citation in numeric mode")
        elif named:
            notes.append("author and year inside a numeric style, counted as citations: "
                         + "; ".join(sorted({snippet(m[0], 40) for m in named})))
            for m in named:
                add_citation(m, counts)
                spans.append(m.span())
    elif CITE.search(mask()) or re.search(r"\[\s*\d", mask()):
        issues.append("citation detected in none mode")

    for m in SPECIES.finditer(mask()):
        counts[("species", normal(m[0]).translate(str.maketrans("⁺⁻", "+-")))] += 1
        spans.append(m.span())

    signs = {m.end(): SIGN.get(m[1].lower(), m[1]) for m in COMPARISON.finditer(mask())}
    visible = mask()
    for m in NUMBER.finditer(visible):
        value = normal(m[0])
        counts[("number", value)] += 1
        spans.append(m.span())
        if m.start() in signs:
            counts[("comparison", signs[m.start()] + value)] += 1
        unit = UNIT_AFTER.match(visible, m.end())
        if unit:
            counts[("unit", unit_key(unit[1]))] += 1
            spans.append(unit.span())
    for m in UNIT_COMPOUND.finditer(mask()):
        counts[("unit", unit_key(m[1]))] += 1
        spans.append(m.span())

    for m in TOKEN.finditer(mask()):
        token = m[0].strip(".,;:" + DASH_CHARS + "—")
        if has_digit(token):
            counts[("identifier", normal(token))] += 1
            spans.append(m.span())

    if has_digit(mask()):
        issues.append("unparsed digit remains: extractor extension required")
    return counts, notes, issues


def load_terms(terms_file, glossaries):
    """Collect technical terms from a one-per-line file and from glossary.md tables."""
    terms = set()
    if terms_file:
        for line in Path(terms_file).read_text(encoding="utf-8-sig").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                terms.add(line)
    for path in glossaries or []:
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            # glossary rows: | # | Term | Type | POS | ... ; the first cell is a row number
            if len(cells) >= 3 and cells[0].isdigit():
                term = cells[1].strip("`*\"“” ")
                if term:
                    terms.add(term)
    return {re.sub(r"\s+", " ", t) for t in terms if t.strip()}


def count_terms(text, terms):
    counts = Counter()
    for term in terms:
        body = r"\s+".join(re.escape(w) for w in term.split(" "))
        pattern = r"(?<![\w])" + body + r"(?:e?s)?(?![\w])"
        n = len(re.findall(pattern, text, flags=re.I))
        if n:
            counts[("term", term.lower())] = n
    return counts


def is_quote(issue):
    """The message quotes the whole unclear passage, so equal messages mean equal text."""
    return ": " in issue and "…" not in issue


def run(args):
    out = Path(args.output).resolve()
    if out in {Path(args.before).resolve(), Path(args.after).resolve()}:
        print("BLOCKED: output must not overwrite either prose input")
        return 2
    rows, notes, issues = [], [], []
    try:
        before_text = Path(args.before).read_text(encoding="utf-8-sig")
        after_text = Path(args.after).read_text(encoding="utf-8-sig")
        before, n1, i1 = extract(before_text, args.citation_style)
        after, n2, i2 = extract(after_text, args.citation_style)
        terms = load_terms(args.terms, args.glossary)
        if args.terms or args.glossary:
            before.update(count_terms(before_text, terms))
            after.update(count_terms(after_text, terms))
            if not terms:
                i1.append("term list given but empty: no terms could be read")
        notes = ["before: " + x for x in n1] + ["after: " + x for x in n2]
        # An unclear passage that stands word for word in both texts was not changed.
        same = Counter(x for x in i1 if is_quote(x)) & Counter(x for x in i2 if is_quote(x))
        notes += ["unclear but identical in both texts: " + x for x in same]
        issues = (["before: " + x for x in (Counter(i1) - same).elements()]
                  + ["after: " + x for x in (Counter(i2) - same).elements()])
        # "ten wells" and "10 wells" are the same number.
        words1, words2 = count_meaning(before_text), count_meaning(after_text)
        for n in NUMBER_WORDS.values():
            w, d = ("meaning", "number word: " + n), ("number", n)
            if words1[w] != words2[w] and words1[w] + before[d] == words2[w] + after[d]:
                notes.append(f"{n}: written as a word in one text and as a digit in the other")
                before[d] = after[d] = words1[w] + before[d]
                del words1[w], words2[w]
        for kind, key in sorted(before.keys() | after.keys()):
            a, b = before[(kind, key)], after[(kind, key)]
            rows.append([kind, key, a, b, "PASS" if a == b else "FAIL"])
        for kind, key in sorted(words1.keys() | words2.keys()):
            a, b = words1[(kind, key)], words2[(kind, key)]
            rows.append([kind, key, a, b, "PASS" if a == b else "REVIEW"])
        status = "BLOCKED" if issues else "FAIL" if any(r[-1] == "FAIL" for r in rows) else "PASS"
    except (OSError, UnicodeError, ValueError) as exc:
        issues, status = [str(exc)], "BLOCKED"
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(["kind", "item", "before", "after", "result"])
    writer.writerows(rows)
    for note in notes:
        writer.writerow(["note", note, "", "", ""])
    for issue in issues:
        writer.writerow(["issue", issue, "", "", "BLOCKED"])
    writer.writerow(["overall", "mechanical inventory", "", "", status])
    report = buffer.getvalue()
    quiet = Counter(r[0] for r in rows if r[-1] == "PASS")
    sys.stdout.write("".join(line + "\n" for line in report.splitlines() if not line.endswith("\tPASS")
                             or line.startswith("overall")))
    print("unchanged: " + (", ".join(f"{k} {n}" for k, n in sorted(quiet.items())) or "nothing found"))
    try:
        out.write_text(report, encoding="utf-8")
    except OSError as exc:
        print("BLOCKED: could not save inventory: " + str(exc))
        status = "BLOCKED"
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[status]


def utf8_streams():
    """UTF-8 on stdout and stderr before anything is printed (--help on a cp949 console)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass        # a replaced or detached stream without reconfigure()


def main(argv=None):
    utf8_streams()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--before", required=True, help="original prose-only file")
    p.add_argument("--after", required=True, help="revised prose-only file")
    p.add_argument("--citation-style", required=True, choices=["author-year", "numeric", "none"])
    p.add_argument("--output", required=True, help="TSV audit path (also printed)")
    p.add_argument("--terms", help="optional file of technical terms, one per line (# comments)")
    p.add_argument("--glossary", nargs="+", help="optional extraction-style glossary.md file(s)")
    args = p.parse_args(argv)
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
