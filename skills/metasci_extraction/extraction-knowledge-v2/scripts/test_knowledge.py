#!/usr/bin/env python3
"""Tests for knowledge.py. Run: python3 test_knowledge.py"""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import knowledge as K

PAGES = [
    "Kim et al. 2023 Nitrate in the Han River. Nitrate may come from manure in rural catchments (Lee "
    "and Park, 2018). " + "Filler text about rivers and seasons. " * 30,
    "The δ15N values ranged from 5.2 to 12.8‰ in wet-\nseason samples. We suggest that sewage was the "
    "main source in the lower reach. " + "More filler about sampling and maps. " * 30,
    "References Lee, S., Park, J., 2018. Manure and nitrate. J. Hydrol. 1, 1-10. "
    "Water Agency, River atlas. Choi, B., 2015. Rivers.",
]
HEAD = """# Kim et al. (2023): Nitrate

## A. Paper Information
- **Title**: Nitrate in the Han River
- **Authors**: Kim, A.; Choi, B.
- **Year**: 2023
- **Journal**: J. Hydrol.
- **DOI**:
- **PDF**: paper.pdf
- **Keywords**: nitrate

## C. This Paper's Own Findings

| Knowledge Claim | 한국어 번역 | Kind | Quote | Reference (APA) | Section | Page |
|---|---|---|---|---|---|---|
"""
MID = """
## D. Knowledge Cited from Others

### 2. Empirical Precedents

| Knowledge Claim | 한국어 번역 | Quote | Reference (APA) | Section | Page |
|---|---|---|---|---|---|
"""
TAIL = """
## E. References
- Lee, S., & Park, J. (2018). Manure and nitrate.
- Water Agency. (n.d.). River atlas.

## G. My Notes
| my | table |
|---|---|
| not | read |
"""
OWN = ("| Wet-season δ15N was 5.2 to 12.8‰. | 값 | result | δ15N values ranged from 5.2 to 12.8‰ in "
       "wet-season samples | Kim et al., 2023 | Results | 2 |\n")
CITED = ("| Rural nitrate may come from manure. | 분뇨 | Nitrate may come from manure in rural catchments "
         "| Lee & Park, 2018 | Introduction | 1 |\n")


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "Knowledge_nitrate"
        self.dir.mkdir()
        (self.dir / "paper.pdf").write_bytes(b"")
        real, K.pdf_pages = K.pdf_pages, lambda _p: PAGES
        self.addCleanup(setattr, K, "pdf_pages", real)

    def write(self, own=OWN, cited=CITED, name="Kim2023.md", tail=TAIL, head=HEAD):
        (self.dir / name).write_text(head + own + MID + cited + tail, encoding="utf-8")

    def run_check(self, *names, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = K.run_check(self.dir, list(names), **kw)
        return code, out.getvalue()

    def expect(self, text, **kw):
        self.write(**kw)
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)
        self.assertIn("to correct 1", out)

    def test_correct_file_passes(self):
        self.write()
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("own findings 1, cited claims 1, median year cited 2018", out)

    def test_quote_not_in_paper(self):
        self.expect("not in the PDF:", cited=CITED.replace("in rural", "in all rural"))

    def test_wrong_page(self):
        self.expect("page 3 given, found on 2", own=OWN.replace("| 2 |", "| 3 |"))

    def test_page_one_too_low(self):
        self.expect("page 1 given, found on 2", own=OWN.replace("| 2 |", "| 1 |"))

    def test_quote_across_two_pages(self):
        self.write(own=OWN.replace("δ15N values", "rivers and seasons … δ15N values").replace("| 2 |", "| 1–2 |"))
        self.assertEqual(self.run_check()[0], 0)

    def test_page_missing(self):
        self.expect("no page", own=OWN.replace("| 2 |", "|  |"))

    def test_number_not_in_quote(self):
        self.expect("number     L", own=OWN.replace("was 5.2", "was 5.3"))

    def test_quote_with_a_skip(self):
        self.write(own=OWN.replace("ranged from 5.2 to", "ranged … 5.2 to"))
        self.assertEqual(self.run_check()[0], 0)

    def test_reference_not_in_paper(self):
        self.expect("Oh 2018 is not in the PDF", cited=CITED.replace("Lee & Park", "Oh & Park"))

    def test_reference_with_wrong_year(self):
        self.expect("Lee 2019 is not in the PDF", cited=CITED.replace("2018", "2019"))

    def test_reference_not_listed(self):
        self.expect("missing from the reference list", tail="\n## E. References\n- Choi, B. (2018). Rivers.\n")

    def test_every_source_needs_a_year(self):
        self.expect("no author and year", cited=CITED.replace("Park, 2018", "Park, 2018; Water Agency"))

    def test_undated_source(self):
        self.write(cited=CITED.replace("Park, 2018", "Park, 2018; Water Agency, n.d."))
        self.assertEqual(self.run_check()[0], 0)

    def test_own_finding_that_cites_somebody_else(self):
        self.expect("own findings", own=OWN.replace("Kim et al., 2023", "Lee & Park, 2018"))

    def test_missing_pdf(self):
        self.expect("PDF not found", head=HEAD.replace("paper.pdf", "gone.pdf"))

    def test_same_paper_twice(self):
        self.write()
        self.write(name="Kim2023_nitrate.md")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("are the same paper", out)

    def test_older_format_is_listed_and_left_alone(self):
        old = ("# Lee 2018\n- **Title**: Manure\n- **Authors**: Lee, S.\n- **Year**: 2018\n\n### 2. EMPIRICAL "
               "PRECEDENTS\n| Knowledge Claim | Reference (APA) | Section |\n|---|---|---|\n| x | Oh, 2010 | 1 |\n")
        (self.dir / "Lee2018.md").write_text(old, encoding="utf-8")
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("old format", (self.dir / "index.md").read_text(encoding="utf-8"))

    def test_index_written_by_hand_is_kept(self):
        self.write()
        (self.dir / "index.md").write_text("# mine\n", encoding="utf-8")
        self.run_check()
        self.assertEqual((self.dir / "index.old.md").read_text(encoding="utf-8"), "# mine\n")
        self.assertIn("| checked |", (self.dir / "index.md").read_text(encoding="utf-8"))

    def test_checking_one_file_keeps_the_state_of_others(self):
        self.write()
        self.write(name="Kim2023_b.md", head=HEAD.replace("Han River", "Nakdong River"),
                   own=OWN.replace("| 2 |", "| 3 |"))
        self.run_check()
        self.run_check("Kim2023.md")
        index = (self.dir / "index.md").read_text(encoding="utf-8")
        self.assertIn("| checked | [link](Kim2023.md)", index)
        self.assertIn("| 1 to correct | [link](Kim2023_b.md)", index)

    def test_no_index(self):
        self.write()
        self.run_check("Kim2023.md", write_index=False)
        self.assertFalse((self.dir / "index.md").exists())


if __name__ == "__main__":
    unittest.main()
