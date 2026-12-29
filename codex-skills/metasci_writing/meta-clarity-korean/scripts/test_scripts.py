#!/usr/bin/env python3
"""Tests for check_kept.py and find_cases.py. Every sentence here was written for the tests."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_kept
import find_cases

BASE = "비소 농도는 우기에 50 µg/L로 건기의 12 µg/L보다 높았다(김철수, 2020). Fe(III)의 환원 때문으로 보인다."


class CheckKept(unittest.TestCase):
    def fails(self, old, new):
        return check_kept.compare(BASE, BASE.replace(old, new))[0]

    def test_same_text(self):
        self.assertEqual(check_kept.compare(BASE, BASE), ([], []))

    def test_changes_that_must_fail(self):
        pairs = [
            ("50 µg/L", "55 µg/L"), ("50 µg/L", "50 mg/L"), ("Fe(III)", "Fe(II)"),
            ("2020", "2021"), ("김철수", "박철수"), ("(김철수, 2020)", ""),
        ]
        for old, new in pairs:
            with self.subTest(old=old, new=new):
                self.assertTrue(self.fails(old, new))

    def test_sign_comparator_and_counter(self):
        for old, new in [("p < 0.05였다", "p > 0.05였다"), ("δ18O는 -7.2‰였다", "δ18O는 7.2‰였다"),
                         ("3년 동안", "3개월 동안"), ("시료 12개", "시료 12곳"), ("δ18O 값", "δ17O 값")]:
            with self.subTest(old=old):
                self.assertTrue(check_kept.compare(old, new)[0])

    def test_same_value_written_differently(self):
        for old, new in [("1,200 mg/L였다", "1200mg/L였다"), ("25℃에서", "25 °C에서"), ("50 μg/L", "50 µg/L")]:
            with self.subTest(old=old):
                self.assertEqual(check_kept.compare(old, new)[0], [])

    def test_particles_do_not_fail(self):
        fail, review = check_kept.compare("비소 농도 50 µg/L 확인", "비소의 농도가 50 µg/L임을 확인")
        self.assertEqual(fail, [])
        self.assertFalse([r for r in review if "없던 말" in r])

    def test_swapped_values(self):
        review = check_kept.compare("A는 10, B는 20이다.", "A는 20, B는 10이다.")[1]
        self.assertTrue(any("순서" in r for r in review))

    def test_invented_word_is_listed(self):
        review = check_kept.compare("산화철 영향 확인", "산화철이 용해되어 준 영향을 확인")[1]
        self.assertTrue(any("용해" in r for r in review))

    def test_meaning_words(self):
        review = check_kept.compare("영향이 있는 것으로 보인다.", "영향이 있다.")[1]
        self.assertTrue(any(r.startswith("확신") for r in review))
        review = check_kept.compare("영향이 있다.", "영향이 없다.")[1]
        self.assertTrue(any(r.startswith("부정") for r in review))

    def test_repeated_term_is_not_a_failure(self):
        fail, review = check_kept.compare("As는 높다. 이는 낮아졌다.", "As는 높다. As는 낮아졌다.")
        self.assertEqual(fail, [])
        self.assertTrue(any("횟수" in r for r in review))

    def test_gap_for_the_author_is_ignored(self):
        self.assertEqual(check_kept.compare("다음 날 도착하였다.", "다음 날 [확인: 도착한 곳, 2곳]에 도착하였다."), ([], []))

    def test_quotation(self):
        self.assertTrue(check_kept.compare('그는 "물이 맑다"고 했다.', '그는 "물이 깨끗하다"고 했다.')[0])


def case(number, source, kind, before, reason="주어가 없다.", **more):
    row = {"id": number, "source_file": f"{source}_x.md", "transform": kind, "pair_type": "쌍",
           "before": before, "after": before + " 고침", "reason": reason, "evidence_grade": 2, "after_scope": "전체"}
    row.update(more)
    return row


CASES = [
    case("R1", "03", "T01", "시료 채취 후 전달"),
    case("U1", "06", "T01", "시료 채취 후 전달"),
    case("U2", "06", "T01", "전혀 다른 문장이다"),
    case("U3", "06", "T01", "시료 채취 후 전달", reason="없음(완성본 대조로 확인)"),
    case("N1", "03", "T04", "수질 검사 지원 확대"),
    case("S1", "08", "T11", "할수 있다"),
]


class FindCases(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.file = self.root / "정제" / "예시" / "cases.jsonl"
        self.file.parent.mkdir(parents=True)
        self.file.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CASES), encoding="utf-8")
        for patch in (mock.patch.object(find_cases, "SAVED", self.root / "home" / "path.txt"),
                      mock.patch.dict("os.environ", {"KOR_V2_DIR": ""})):
            patch.start()
            self.addCleanup(patch.stop)

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = find_cases.main(list(args))
        return code, out.getvalue()

    def test_genre_decides_between_equals(self):
        for genre, first in (("report", "R1"), ("paper", "U1")):
            hits, _ = find_cases.search(CASES, "1", genre, "시료 채취 후 전달")
            self.assertEqual(hits[0]["id"], first)

    def test_close_match_beats_genre(self):
        hits, _ = find_cases.search(CASES, "1", "paper", "시료 채취 후 전달")
        self.assertEqual([h["id"] for h in hits], ["U1", "R1", "U2"])

    def test_stated_problem_is_matched_with_the_reason(self):
        rows = CASES + [case("P1", "08", "T17", "농도가 높다", reason="무엇과 비교하는지 알 수 없다.")]
        self.assertEqual(find_cases.search(rows, genre="paper", problem="비교 대상이 없다")[0][0]["id"], "P1")

    def test_cases_without_reason_and_spelling_are_left_out(self):
        ids = {h["id"] for h in find_cases.search(CASES, limit=99)[0]}
        self.assertEqual(ids, {"R1", "U1", "U2", "N1"})

    def test_missing_collection(self):
        self.assertEqual(self.run_main("--question", "1")[0], 3)
        self.assertEqual(self.run_main("--cases", str(self.root / "none"), "--question", "1")[0], 3)

    def test_remember(self):
        self.assertEqual(self.run_main("--cases", str(self.root), "--remember")[0], 0)
        code, out = self.run_main("--question", "2")
        self.assertEqual(code, 0)
        self.assertIn("[N1]", out)

    def test_by_number(self):
        self.assertIn("[U2]", self.run_main("--cases", str(self.root), "--id", "U2")[1])
        self.assertEqual(self.run_main("--cases", str(self.root), "--id", "zz")[0], 1)


if __name__ == "__main__":
    unittest.main()
