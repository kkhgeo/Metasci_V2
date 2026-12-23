#!/usr/bin/env python3
"""Regression tests for synthesize.py and check_profile.py. Run: python3 test_synthesize.py

Builds a three-paper toy corpus in a temp folder. Needs the extraction-style-v2
scripts next to this skill (the normal repository layout).
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "synthesize.py"
CHECKER = HERE / "check_profile.py"

LOGIC = """# Lens A
## E. Sentence frame catalog

### E.1 Introduction (P2) — 2 frames

| # | Code | Abstracted template | Original sentence | Src | R/S |
|---|------|---------------------|-------------------|-----|-----|
| 1 | A1 | `[TOPIC] is important.` | "x" | P2-S1 | S |
| 2 | **Z** · *Gap-Rider* | `However, [GAP].` | "y" | P2-S2 | S |

### E.2 Results (P3) — 2 frames

#### A sub-block (P3)

| # | Frame | Abstracted Template | Original Sentence | Source |
|---|-------|--------------------|-------------------|--------|
| 3 | **F5 Figure-Entry** | "[FIG] shows [X]." | "z" | P3-S1 |
| 4 | I1/C1 | "Although [X], [Y]." | "w" | P3-S2 |

### E.3 Figure captions — described

| # | Code | Abstracted template | Original sentence | Src | R/S |
|---|------|---------------------|-------------------|-----|-----|
| 5 | F1 | `Caption.` | "c" | P9-S1 | S |

## E.4 Anchor validation

| # | Code | Abstracted template | note |
|---|------|---------------------|------|
| 1 | A1 | not a frame | x |

## F. Analysis summary
"""


def make_paper(root: Path, slug: str, journal: str, sections: dict[str, str],
               frames_total: int = 5) -> None:
    p = root / "papers" / slug
    (p / "sections").mkdir(parents=True)
    for sid, text in sections.items():
        (p / "sections" / f"{sid}.txt").write_text(text, encoding="utf-8")
    scheme = "".join(s for s in "IMRDC" if s in sections)
    (p / "manifest.json").write_text(json.dumps({
        "slug": slug,
        "paper": {"journal": journal, "year": 2020},
        "prep": {"section_scheme": scheme, "prep_version": "2.0.0"},
        "measured": {"sections": {s: {"tokens": 10, "sentences": 1, "avg_sent_len": 10,
                                      "hedges_per_1k": 0, "passive_per_1k": 0}
                                  for s in sections}},
        "frames": {"total": frames_total},
        "red_flags": ["no roadmap sentence"], "distinctive_moves": [],
    }), encoding="utf-8")
    for name, version in (("wordlist", "3.0.0"), ("phrases", "2.0.0")):
        (p / f"{name}.stats.json").write_text(json.dumps({f"{name}_version": version}),
                                              encoding="utf-8")
    (p / "logic.md").write_text(LOGIC, encoding="utf-8")
    (p / "wordlist.tsv").write_text(
        "type\tA\tI\tR\ttotal\trange\tfamily\tpos\tclass\n"
        "approach\t1\t1\t1\t3\t3\tapproach\tNOUN\tacademic\n"
        "abstractonly\t2\t0\t0\t2\t1\tabstractonly\tNOUN\tother\n", encoding="utf-8")
    (p / "phrases.tsv").write_text(
        "phrase\tn\tA\tI\tR\ttotal\tper_million\trange\tbundle\ttopic\tnested_in\t"
        "function\tsubfunction\n"
        "as a result\t3\t0\t0\t1\t1\t0\t1\tno\tno\t\ttext\tresultative\n", encoding="utf-8")


def run(*args: str, script: Path = SCRIPT) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *args],
                          capture_output=True, text=True, encoding="utf-8")


def table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


class SynthesisTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "corpus"
        i = "Groundwater matters. However, little is known."
        make_paper(self.root, "alpha-2020-one", "Science Advances 6, e1",
                   {"A": "As a result we win.", "I": i,
                    "R": "As a result, levels fell. However, we note this.",
                    "D": "This may matter."})
        make_paper(self.root, "beta-2021-two", "Science Advances 7, e2",
                   {"I": i, "R": "Levels rose as a result of pumping."})      # fused
        make_paper(self.root, "gamma-delta-2022-three", "Nature Communications 13, 1",
                   {"I": i, "R": "Levels rose.", "D": "As a result, storage fell."})
        self.out = self.root / "synthesis"

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        r = run(str(self.root))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def test_phrase_used_once_per_paper_counts_toward_range(self):
        self.build()
        rows = {r["phrase"]: r for r in table(self.out / "phrases.tsv")}
        r = rows["as a result"]
        self.assertEqual(r["papers"], "3")          # once in each paper
        self.assertEqual(r["of"], "3")
        self.assertEqual(r["R_papers"], "1")        # alpha: pure Results
        self.assertEqual(r["RD_papers"], "1")       # beta: fused
        self.assertEqual(r["D_papers"], "1")        # gamma
        self.assertEqual(r["total"], "3")           # the abstract's use is not counted
        self.assertEqual(r["function"], "text:resultative")
        self.assertEqual(r["v:Science Advances"], "2")
        self.assertEqual(r["in_papers"], "alpha-2020 beta-2021 gamma-delta-2022")

    def test_function_words_and_zero_papers(self):
        self.build()
        rows = {r["word"]: r for r in table(self.out / "function-words.tsv")}
        self.assertEqual(rows["however"]["papers"], "3")
        self.assertEqual(rows["may"]["papers"], "1")
        self.assertEqual(rows["may"]["zero_papers"], "2")
        self.assertEqual(rows["might"]["papers"], "0")

    def test_words_skip_abstract_only(self):
        self.build()
        rows = {r["type"]: r for r in table(self.out / "words.tsv")}
        self.assertIn("approach", rows)
        self.assertEqual(rows["approach"]["general"], "academic")
        self.assertEqual(rows["approach"]["papers"], "3")
        self.assertNotIn("abstractonly", rows)

    def test_frames_parse_code_variants_and_skip_captions(self):
        self.build()
        rows = [r for r in table(self.out / "frames.tsv") if r["paper"] == "beta-2021"]
        self.assertEqual([(r["section"], r["code"], r["shape"]) for r in rows],
                         [("I", "A1", ""), ("I", "Z", "Gap-Rider"),
                          ("RD", "F5", "Figure-Entry"), ("RD", "I1", "")])
        self.assertEqual(rows[2]["src"], "P3-S1")
        self.assertEqual(rows[2]["template"], "[FIG] shows [X].")     # quotes stripped
        self.assertEqual(rows[0]["template"], "[TOPIC] is important.")  # backticks stripped
        meta = json.loads((self.out / "synthesis.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["checks"]["frame_problems"], {})   # 4 + 1 caption = 5

    def test_check_fresh_then_stale(self):
        self.build()
        self.write_profile()
        self.assertEqual(run(str(self.root), "--check").returncode, 0)
        f = self.root / "papers" / "beta-2021-two" / "sections" / "I.txt"
        f.write_text(f.read_text(encoding="utf-8") + " New sentence.", encoding="utf-8")
        r = run(str(self.root), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("beta-2021-two", r.stdout)

    # ---- the profile
    def tables_id(self) -> str:
        return json.loads((self.out / "synthesis.json").read_text())["tables_id"]

    def write_profile(self, body: str = "", tables: str | None = None) -> None:
        head = f"> Tables: {tables or self.tables_id()}\n"
        (self.out / "profile").mkdir(exist_ok=True)
        (self.out / "profile" / "I.md").write_text(head + body, encoding="utf-8")
        (self.root / "style_profile.md").write_text(head, encoding="utf-8")

    def check_profile(self, body: str, tables: str | None = None):
        self.build()
        self.write_profile(body, tables)
        return run(str(self.root), script=CHECKER)

    def test_check_tells_an_old_profile_from_a_fresh_one(self):
        self.build()
        self.assertEqual(run(str(self.root), "--check").returncode, 3)      # none yet
        self.write_profile()
        self.assertEqual(run(str(self.root), "--check").returncode, 0)
        make_paper(self.root, "delta-2023-four", "Water Research 5",
                   {"I": "Water moves.", "R": "Levels rose.", "D": "It may."})
        self.assertEqual(run(str(self.root), "--check").returncode, 1)
        self.build()                                    # tables rebuilt, profile not
        r = run(str(self.root), "--check")
        self.assertEqual(r.returncode, 3, r.stdout)
        self.assertIn("I.md was written on other tables", r.stdout)

    def test_an_edited_card_makes_the_layer_stale(self):
        card = self.root / "papers" / "beta-2021-two" / "card.md"
        card.write_text("one", encoding="utf-8")
        self.build()
        self.write_profile()
        card.write_text("two", encoding="utf-8")
        self.assertEqual(run(str(self.root), "--check").returncode, 1)

    def test_profile_claims_that_hold(self):
        r = self.check_profile(
            "- `however`: 3 of 3 papers; `might`: 0 in 3 of 3\n"
            "- `however` is used in 3 of the 3 papers\n"
            "- `little is known`: 3 of 3\n"
            "- `however`: 2 of the 2 Science Advances papers\n"
            "- `may`: 0 in 3 of 3; `may`: 0 in 1 of 3, body sections\n"
            "- A1 General: 3 of 3, 3 frames\n"
            "- `[TOPIC] is important.` (alpha-2020 P2-S1, A1)\n")
        self.assertEqual(r.returncode, 1, r.stdout)     # only the body-wide `may` is wrong
        self.assertEqual(r.stdout.count("DIFF zero"), 1, r.stdout)
        self.assertIn("L6", r.stdout)
        self.assertNotIn("UNCHECKED", r.stdout)

    def test_every_claim_reads_the_whole_section(self):
        # the last words first, then the first ones: a reader that does not rewind misses them
        r = self.check_profile("- `little is known`: 3 of 3\n- `groundwater matters`: 3 of 3\n"
                               "- `however`: 3 of 3\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_profile_claims_that_do_not_hold(self):
        for body in ("`however`: 9 of 9", "`however`: 2 of 3", "`might`: 0 in 2 of 3",
                     "`in the light of`: 3 of 3", "A1 General: 2 of 7", "A1 General: 2 of 3",
                     "`[OTHER].` (alpha-2020 P2-S1)", "see alpha-2020 P9-S9",
                     "see omega-2020 P2-S1"):
            r = self.check_profile(body + "\n")
            self.assertEqual(r.returncode, 1, body + r.stdout)
            self.assertIn("DIFF", r.stdout, body)
        r = self.check_profile("", tables="0" * 12)
        self.assertEqual(r.returncode, 1)

    def test_untested_counts_are_listed(self):
        r = self.check_profile("The first paragraph gives the setting in 2 of 3 papers.\n")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("UNCHECKED counts on 1 line(s): L2", r.stdout)

    # ---- the tables
    def test_frame_type_header_of_the_extraction_guide(self):
        for p in (self.root / "papers").iterdir():
            (p / "logic.md").write_text(LOGIC.replace("| # | Code |", "| # | Frame Type |"),
                                        encoding="utf-8")
        self.build()
        self.assertEqual(len(table(self.out / "frames.tsv")), 12)

    def test_section_of_a_frame_comes_from_its_address(self):
        p = self.root / "papers" / "alpha-2020-one"
        (p / "numbered.txt").write_text("## I\n\n[P1-S1] a.\n\n[P2-S1] b.\n\n## R\n\n[P3-S1] c.\n",
                                        encoding="utf-8")
        (p / "logic.md").write_text(LOGIC.replace("### E.2 Results (P3)", "### Water levels"),
                                    encoding="utf-8")
        self.build()
        rows = [r["section"] for r in table(self.out / "frames.tsv") if r["paper"] == "alpha-2020"]
        self.assertEqual(rows, ["I", "I", "R", "R"])

    def test_same_author_and_year_stay_two_papers(self):
        make_paper(self.root, "alpha-2020-other", "Water Research 5", {"I": "Water.", "R": "It rose."})
        self.build()
        ids = {r["paper"] for r in table(self.out / "frames.tsv")}
        self.assertEqual(ids, {"alpha-2020-one", "alpha-2020-other", "beta-2021",
                               "gamma-delta-2022"})
        row = next(r for r in table(self.out / "frame-summary.tsv")
                   if r["section"] == "I" and r["family"] == "A")
        self.assertEqual((row["papers"], row["of"]), ("4", "4"))

    def test_venue_spellings_are_one_venue(self):
        for slug, name in (("d-2023-x", "Science of the Total Environment 5"),
                           ("e-2023-x", "Science of The Total Environment, 700")):
            make_paper(self.root, slug, name, {"I": "Water.", "R": "It rose."})
        self.build()
        meta = json.loads((self.out / "synthesis.json").read_text())
        self.assertEqual(sorted(meta["venues"].values()), [1, 2, 2])

    def test_missing_count_file_stops_with_the_command(self):
        (self.root / "papers" / "beta-2021-two" / "wordlist.tsv").unlink()
        r = run(str(self.root))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("wordlist.py", r.stderr)
        self.assertIn("beta-2021-two", r.stderr)

    def test_mixed_extraction_versions_warn(self):
        self.assertNotIn("mixed", self.build().stdout)
        f = self.root / "papers" / "beta-2021-two" / "manifest.json"
        f.write_text(f.read_text().replace('"2.0.0"', '"1.1.0"'))
        self.assertIn("mixed extraction: beta-2021-two", self.build().stdout)

    def test_bundle_needs_three_papers(self):
        texts = ["on the basis of this."] * 2 + ["Levels rose."]
        for p, x in zip(sorted((self.root / "papers").iterdir()), texts):
            (p / "sections" / "I.txt").write_text(x, encoding="utf-8")
        self.build()
        rows = {r["phrase"]: r for r in table(self.out / "phrases.tsv")}
        self.assertEqual(rows["on the basis of"]["papers"], "2")
        self.assertEqual(rows["on the basis of"]["corpus_bundle"], "")

    def test_korean_refused(self):
        (self.root / "papers" / "beta-2021-two" / "sections" / "I.txt").write_text(
            "지하수의 수위가 낮아졌다. " * 9, encoding="utf-8")
        self.assertIn("Korean", run(str(self.root)).stderr)

    def test_check_absent(self):
        self.assertEqual(run(str(self.root), "--check").returncode, 2)

    def test_fewer_than_three_papers_refused(self):
        r = run(str(self.root), "--papers", "alpha-2020-one,beta-2021-two")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("at least 3", r.stderr)

    def test_lookup_names_the_papers(self):
        r = run(str(self.root), "--lookup", "as a result", "--lookup", "may")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        tab = "\t"
        self.assertIn(tab.join(["beta-2021", "Science Advances", "0", "-", "-", "1", "-", "-", "1"]), lines)
        self.assertIn(tab.join(["alpha-2020", "Science Advances", "0", "-", "1", "-", "0", "-", "1"]), lines)
        self.assertIn(tab.join(["papers", "all", "0/3", "0/0", "1/2", "1/1", "1/2", "0/0", ""]), lines)
        # per venue, per section: the denominator is that venue's papers with the section
        self.assertIn(tab.join(["papers", "Science Advances", "0/2", "-", "1/1", "1/1", "0/1", "-", ""]), lines)
        self.assertIn(tab.join(["papers", "Nature Communications", "0/1", "-", "0/1", "-", "1/1", "-", ""]), lines)

    def test_no_mean_rate_columns(self):
        self.build()
        for name in ("phrases.tsv", "words.tsv", "function-words.tsv", "measured.tsv"):
            header = (self.out / name).read_text(encoding="utf-8").splitlines()[0]
            self.assertNotIn("mean", header.lower())
            self.assertNotIn("avg_of", header.lower())


if __name__ == "__main__":
    unittest.main(verbosity=1)
