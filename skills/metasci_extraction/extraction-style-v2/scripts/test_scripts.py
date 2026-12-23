#!/usr/bin/env python3
"""Regression tests for prep.py, number.py, wordlist.py and phrases.py.

    python3 scripts/test_scripts.py

Each case is a fault once found on a real paper. Needs no PDF and no extractor.
"""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import number  # noqa: E402
import prep    # noqa: E402

FILL = "Water flows downhill and the wells respond to it.\n" * 20
REFS = "".join(f"{i}. A. Author, Title. J. Hydrol. {i}, 1-9 ({1990 + i}).\n" for i in range(1, 25))


def paper(*parts):
    return "Title\nAbstract text. Results show a decline.\n" + "".join(
        f"{h}\n{FILL}" if h not in ("References", "REFERENCES AND NOTES") else f"{h}\n{REFS}" for h in parts)


def split(text, marks=None):
    m = prep.parse_marks(marks, text)[0] if marks else {}
    starts, back, notes = prep.detect(text, m)
    return prep.slice_sections(text, starts, back), notes


def run(script, *args):
    return subprocess.run([sys.executable, "-B", str(HERE / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


class Hyphens(unittest.TestCase):
    def test_line_end(self):
        d = prep.dehyphenate
        self.assertEqual(d(prep.normalize("arti-\nﬁcial")), "artificial")
        self.assertEqual(d("vulnerabil\ufffeity"), "vulnerability")
        self.assertEqual(d("a long-term record; the long-\nterm mean"), "a long-term record; the long-term mean")
        self.assertEqual(d("groundwater falls; ground-\nwater rises"), "groundwater falls; groundwater rises")

    def test_suspended_hyphen_kept(self):
        self.assertEqual(prep.dehyphenate("pre- and post-monsoon"), "pre- and post-monsoon")

    def test_spaced_fragment(self):
        self.assertEqual(prep.dehyphenate("it suggests; it sug- gests"), "it suggests; it suggests")


class Sections(unittest.TestCase):
    def ids(self, *heads):
        return "".join(k for k in split(paper(*heads))[0])

    def test_title_case_and_numbers(self):
        self.assertEqual(self.ids("1. Introduction", "2. Materials and Methods", "3. Results and Discussion",
                                  "4. Summary and Conclusions", "References"), "AIMRC")
        self.assertEqual(self.ids("1 | INTRODUCTION", "2 | METHODS", "3 | RESULTS", "4 | DISCUSSION"), "AIMRD")

    def test_methods_last(self):
        s, _ = split(paper("INTRODUCTION", "RESULTS", "DISCUSSION", "MATERIALS AND METHODS", "REFERENCES AND NOTES"))
        self.assertEqual("".join(s), "AIRDM")
        self.assertNotIn("Author", s["M"])

    def test_methods_after_references(self):
        s, _ = split(paper("Introduction", "Results", "Discussion", "References", "Methods"))
        self.assertIn("M", s)
        self.assertNotIn("Author", s["D"])

    def test_site_description_goes_to_methods(self):
        s, _ = split(paper("1. Introduction", "2. Study Area", "3. Materials and Methods", "4. Results"))
        self.assertTrue(s["M"].startswith("2. Study Area"))

    def test_wrapped_sentence_is_no_heading(self):
        t = paper("Introduction", "Results").replace(
            FILL, FILL + "The numerical details of the model are discussed in\nMaterials and Methods\nand below.\n", 1)
        s, _ = split(t + "Materials and Methods\n" + FILL)
        self.assertIn("discussed in", s["I"])

    def test_back_matter(self):
        s, _ = split(paper("Introduction", "Methods", "Results", "Conclusions")
                     + "Funding Open access funding provided by X.\n" + "References\n" + REFS)
        self.assertNotIn("Funding", s["C"])

    def test_missing_discussion_is_flagged(self):
        _, notes = split(paper("Introduction", "Methods", "Results", "Conclusions"))
        self.assertTrue(any("CHECK" in n for n in notes))


class Marks(unittest.TestCase):
    def test_whole_line_wins_over_abstract(self):
        t = paper("Introduction", "Methods", "Results")
        self.assertTrue(split(t, "R=Results")[0]["R"].startswith("Results\nWater"))

    def test_ambiguous_mark_stops(self):
        with self.assertRaises(SystemExit):
            prep.parse_marks("I=Water flows", paper("Methods", "Results"))
        self.assertIn("I", prep.parse_marks("I=Water flows#1", paper("Methods", "Results"))[0])

    def test_comma_inside_a_mark(self):
        t = "Title\nGroundwater, a vital resource\n" + paper("Methods", "Results")
        self.assertEqual("".join(split(t, "I=Groundwater, a vital,R=Results")[0]), "AIMR")


class Furniture(unittest.TestCase):
    def test_running_header(self):
        pages = [f"Kim et al. / Agric. Ecosyst. 199 (2015) {i}\nLine {'abcdefgh'[i]} of the prose here.\n{i} of 8"
                 for i in range(8)]
        out, found = prep.drop_page_furniture(pages)
        self.assertEqual(len(found), 2)
        self.assertIn("Line c", out[2])
        self.assertNotIn("Kim", "".join(out))


class Pipeline(unittest.TestCase):
    def test_counts_and_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "p.txt"
            src.write_text("Title\nIt was found that the level fell.\nIntroduction\nIt was found that the level fell. "
                           "Kim et al. (2015) agree.\nMethods\nWells were sampled in the case of rain.\n"
                           "Results\nIn the case of rain the level rose (Fig. 3). It rose in the case of rain.\n",
                           encoding="utf-8")
            r = run("prep.py", src, "--slug", "p", "--out", tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            folder = Path(tmp) / "papers" / "p"
            for s in ("wordlist.py", "phrases.py"):
                self.assertEqual(run(s, folder).returncode, 0)
            with open(folder / "phrases.tsv", encoding="utf-8") as fh:
                rows = {x["phrase"]: x for x in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}
            self.assertNotIn("it was found that", rows)      # abstract + one section
            self.assertEqual(rows["in the case of"]["bundle"] + rows["in the case of"]["total"],
                             "yes3")
            self.assertEqual(run("number.py", folder, "--propose").returncode, 0)
            r = run("number.py", folder)
            self.assertEqual(r.returncode, 0, r.stderr)
            text = (folder / "numbered.txt").read_text(encoding="utf-8")
            self.assertIn("[P1-S2] Kim et al. (2015) agree.", text)
            tsv = folder / "paragraphs.tsv"
            tsv.write_text(tsv.read_text(encoding="utf-8") + "R\ttext\tNot in the paper\n", encoding="utf-8")
            self.assertEqual(run("number.py", folder).returncode, 1)


if __name__ == "__main__":
    unittest.main()
