#!/usr/bin/env python3
"""Find corrections in the author's KOR_V2 collection that resemble a problem in a draft.

    find_cases.py --question 1 --genre report --text "시료 도착 후 직접 인계" --problem "주어가 없다"
    find_cases.py --genre paper --problem "무엇과 비교"      (all seven questions)
    find_cases.py --id D-09
    find_cases.py --cases "G:/.../KOR_V2" --remember

The collection is not part of this skill. Its place is taken from --cases, then KOR_V2_DIR, then the
path saved by --remember (~/.metasci/kor_v2_path.txt). Exit codes: 0 found, 1 nothing found,
2 wrong use, 3 the collection cannot be reached.
"""

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

SAVED = Path.home() / ".metasci" / "kor_v2_path.txt"
INSIDE = ("cases.jsonl", "예시/cases.jsonl", "정제/예시/cases.jsonl", "KOR_V2/정제/예시/cases.jsonl")

QUESTIONS = {
    "1": ("누가 무엇을 하는지 문장 안에 있는가", {"T01"}),
    "2": ("명사만 늘어놓아 관계를 숨기지 않았는가", {"T04"}),
    "3": ("이어진 말과 꾸미는 말이 한 가지로 읽히는가", {"T02", "T03", "T16"}),
    "4": ("낱말이 뜻에 맞고 충분히 구체적인가", {"T09", "T10", "T17", "T20"}),
    "5": ("없어도 뜻이 같은 말이 있는가", {"T06", "T07"}),
    "6": ("독자가 앞 문장에서 이 문장으로 따라올 수 있는가", {"T18", "T19"}),
    "7": ("근거가 허락하는 만큼만 말하는가", {"T15"}),
}
SOURCES = {
    "02": "국립국어원 채점 기준",
    "03": "공문서 교정",
    "04": "대학 첨삭(글쓰기 기초)",
    "05": "대학 첨삭(인문사회)",
    "06": "대학 첨삭(과학기술)",
    "07": "대학 첨삭(사회과학)",
    "08": "대학생 글 오류 연구",
}
# Lower comes first. Everything stays reachable: a good match in another genre beats a poor one here.
GENRE_ORDER = {
    "report": {"03": 0, "02": 1, "08": 1, "06": 1, "07": 1, "05": 2, "04": 2},
    "paper": {"06": 0, "07": 0, "05": 0, "04": 1, "08": 1, "02": 1, "03": 2},
}


def locate(given):
    """Return the path of cases.jsonl, or None."""
    places = [given] if given else [os.environ.get("KOR_V2_DIR")]
    if not given and SAVED.is_file():
        places.append(SAVED.read_text(encoding="utf-8").strip())
    for place in filter(None, places):
        root = Path(place).expanduser()
        if root.is_file():
            return root
        for tail in INSIDE:
            if (root / tail).is_file():
                return root / tail
    return None


def load(path):
    with open(path, encoding="utf-8-sig") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def bigrams(text):
    kept = "".join(ch for ch in text if ch.isalnum())
    return Counter(kept[i : i + 2] for i in range(len(kept) - 1))


def coverage(wanted, text):
    """Share of the letter pairs of `wanted` that `text` also has."""
    a, b = bigrams(wanted), bigrams(text)
    total = sum(a.values())
    return sum((a & b).values()) / total if total else 0.0


def has_reason(case):
    reason = case.get("reason") or ""
    return bool(reason) and not reason.startswith(("없음", "원문 설명 없음")) and "설명 없이" not in reason


def usable(case):
    return case.get("pair_type") == "쌍" and case.get("before") and case.get("after") and has_reason(case)


def search(cases, question=None, genre=None, text="", problem="", limit=8):
    kinds = QUESTIONS[question][1] if question else set().union(*(q[1] for q in QUESTIONS.values()))
    found = [c for c in cases if usable(c) and c.get("transform") in kinds]

    def rank(case):
        distance = GENRE_ORDER[genre][case["source_file"][:2]] if genre else 0
        # The stated reason names the problem, so it says more than shared words do.
        score = coverage(text, case["before"]) + 2 * coverage(problem, case["reason"])
        # A whole-text revision is hard to compare with one sentence.
        return (-(score - 0.15 * distance), len(case["before"]) > 250, case["id"])

    found.sort(key=rank)
    return found[:limit], len(found)


def clip(text, size=320):
    text = " ".join(text.split())
    return text if len(text) <= size else text[:size] + " …(줄임)"


def show(case):
    source = SOURCES.get(case["source_file"][:2], case["source_file"])
    print(f"[{case['id']}] {source}")
    print(f"  전: {clip(case.get('before') or '(없음)')}")
    print(f"  후: {clip(case.get('after') or '(없음)')}")
    print(f"  이유: {clip(case.get('reason') or '(없음)')}")
    if case.get("evidence_grade") == 3:
        print("  주의: 이유는 자료를 정리한 사람이 쓴 것입니다.")
    if case.get("after_scope") == "부분":
        print("  주의: 고친 글은 일부만 실려 있습니다.")
    print()


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", help="the KOR_V2 folder, or cases.jsonl itself")
    parser.add_argument("--remember", action="store_true", help="save the place given with --cases")
    parser.add_argument("--question", choices=sorted(QUESTIONS))
    parser.add_argument("--genre", choices=sorted(GENRE_ORDER))
    parser.add_argument("--text", default="", help="the phrase or sentence from the draft")
    parser.add_argument("--problem", default="", help="the problem in a few Korean words, matched with the reasons")
    parser.add_argument("--id", help="show one case by its number")
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args(argv)
    if args.remember and not args.cases:
        parser.error("--remember needs --cases")
    if args.limit < 1:
        parser.error("--limit must be 1 or more")

    path = locate(args.cases)
    if path is None:
        print("KOR_V2 자료를 찾지 못했습니다. --cases로 폴더를 알려 주거나, 사례 없이 진행하십시오.", file=sys.stderr)
        return 3
    if args.remember:
        SAVED.parent.mkdir(parents=True, exist_ok=True)
        SAVED.write_text(str(path.resolve()) + "\n", encoding="utf-8")
        print(f"자료 위치를 기억했습니다: {path}")
        if not (args.question or args.text or args.problem or args.id):
            return 0

    try:
        cases = load(path)
    except (OSError, ValueError) as error:
        print(f"자료를 읽지 못했습니다: {error}", file=sys.stderr)
        return 3

    if args.id:
        hits = [c for c in cases if c["id"] == args.id]
        total = len(hits)
    else:
        hits, total = search(cases, args.question, args.genre, args.text, args.problem, args.limit)
    if not hits:
        print("맞는 사례가 없습니다.")
        return 1
    if not args.id:
        title = f"질문 {args.question} ({QUESTIONS[args.question][0]})" if args.question else "모든 질문"
        print(f"{title}: 이유가 있는 사례 {total}건 중 {len(hits)}건\n")
    for case in hits:
        show(case)
    if not args.id:
        print("낱말이 비슷한 순서입니다. 문제가 같은지는 읽고 판단하십시오.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
