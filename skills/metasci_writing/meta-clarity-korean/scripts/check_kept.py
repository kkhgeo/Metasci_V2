#!/usr/bin/env python3
"""Compare a Korean draft with its revision and show what may no longer be the same.

    check_kept.py before.txt after.txt

FAIL    a value, unit, citation, symbol, Latin-script term, or quotation was lost or is new
REVIEW  something a person has to look at: words of negation, certainty, cause, or direction whose
        count changed, items used a different number of times, values in another order, new words

Exit codes: 0 nothing to look at, 1 REVIEW only, 2 FAIL, 3 could not run.
A pass does not mean that the meaning is the same.
"""

import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
UNIT = r"(?:\s?(?:%p|%|‰|℃|°C|°|[A-Za-zµΩ]+(?:[/·][A-Za-zµΩ]+\d?|\s?[A-Za-z]+[-−⁻]\d|[-−⁻][\d¹²³]|[²³])*))?"
COUNTER = r"(?:\s?(?:만|억|조)?\s?(?:개월|개소|시간|퍼센트|세기|년대|배|년|월|일|개|명|건|편|회|차|곳|종|분|초|원|톤|점|쌍|호|장|절))?"
VALUE = re.compile(rf"(?:[<>≤≥=≈~±]\s?)?(?<![A-Za-z\d.])[-−+]?{NUMBER}(?:{UNIT}(?![A-Za-z])|)(?:{COUNTER})")
LATIN = re.compile(r"[A-Za-zΑ-Ωα-ω][A-Za-zΑ-Ωα-ω\d₀-₉⁰-⁹⁺⁻]*(?:\([IVX]+\))?(?:[-–][A-Za-z\d]+)*[+]?")
QUOTE = re.compile(r"[\"“]([^\"“”\n]+)[\"”]|[「『]([^」』\n]+)[」』]")
CITATION = re.compile(r"([A-Za-z가-힣][A-Za-z가-힣.&\- ]*?)\s*(?:,\s*|\(\s*)((?:19|20)\d{2}[a-z]?)")

GAP = re.compile(r"\[확인:[^\]\n]*\]")  # a gap left for the author is not part of the text

MEANING = {
    "부정": r"않|없|아니|못하|못했|불가",
    "확신의 정도": r"보인다|보였|판단|추정|추측|시사|가능성|수 있|것으로|듯하|경향|아마|반드시|분명|확실|입증|증명",
    "원인": r"때문|인해|따라서|그러므로|므로|의해|원인|영향|결과로|덕분|탓",
    "방향": r"증가|감소|상승|하락|높|낮|많|적은|적었|늘|줄|확대|축소",
    "범위": r"모든|모두|전체|일부|대부분|항상|주로|만이|뿐|최대|최소|이상|이하|초과|미만",
}
PARTICLES = sorted(
    "으로부터 에서부터 으로써 으로서 에서는 에서의 에게서 으로는 으로 에서 에게 까지 부터 보다 처럼 마다 "
    "이나 이며 이고 이다 하고 하며 하여 하는 하였다 했다 한다 되는 되어 되었다 된다 된 한 할 함 됨 "
    "임을 임이 "
    "은 는 이 가 을 를 의 에 와 과 도 만 로 나 고".split(),
    key=len,
    reverse=True,
)


def clean(text):
    text = unicodedata.normalize("NFC", text)
    text = text.replace("μ", "µ").replace("−", "-").replace("℃", "°C").replace("～", "~")
    return re.sub(r"[ \t\u00a0]+", " ", text)


def squeeze(items):
    return [re.sub(r"[\s,]", "", item) for item in items]


def values(text):
    return squeeze(m.group() for m in VALUE.finditer(text))


def quotes(text):
    return [" ".join((a or b).split()) for a, b in QUOTE.findall(text)]


def citations(text):
    found = []
    for author, year in CITATION.findall(text):
        name = re.sub(r"\s*(?:등|외|et al\.?)$", "", author.strip())
        found.append(f"{name.split()[-1] if name.split() else name} {year}")
    return found


def stem(word):
    for particle in PARTICLES:
        if word.endswith(particle) and len(word) - len(particle) >= 2:
            return word[: -len(particle)]
    return word


def new_words(before, after):
    old = re.sub(r"\s", "", before)
    fresh = []
    for word in re.findall(r"[가-힣]{2,}", after):
        if word in PARTICLES:  # what follows a value or a symbol
            continue
        root = stem(word)
        if root not in old and word not in fresh:
            fresh.append(word)
    return fresh


def compare(before, after):
    before, after = clean(before), GAP.sub("", clean(after))
    fail, review = [], []
    kinds = (
        ("값과 단위", values),
        ("영문 용어와 기호", lambda t: LATIN.findall(t)),
        ("인용", citations),
        ("직접 인용과 서명", quotes),
    )
    for name, extract in kinds:
        old, new = Counter(extract(before)), Counter(extract(after))
        lost, added = sorted(set(old) - set(new)), sorted(set(new) - set(old))
        if lost:
            fail.append(f"{name} 사라짐: {', '.join(lost)}")
        if added:
            fail.append(f"{name} 새로 생김: {', '.join(added)}")
        moved = [f"{k} {old[k]}→{new[k]}번" for k in sorted(set(old) & set(new)) if old[k] != new[k]]
        if moved:
            review.append(f"{name} 횟수: {', '.join(moved)}")
    if Counter(values(before)) == Counter(values(after)) and values(before) != values(after):
        review.append("값의 순서가 바뀌었습니다. 값마다 가리키는 대상이 그대로인지 보십시오.")
    for name, pattern in MEANING.items():
        old, new = Counter(re.findall(pattern, before)), Counter(re.findall(pattern, after))
        changed = [f"{k.strip()} {old[k]}→{new[k]}" for k in sorted(set(old) | set(new)) if old[k] != new[k]]
        if changed:
            review.append(f"{name}: {', '.join(changed)}")
    fresh = new_words(before, after)
    if fresh:
        review.append(f"원문에 없던 말: {', '.join(fresh)}")
    return fail, review


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 3
    try:
        before, after = (Path(p).read_text(encoding="utf-8-sig") for p in args)
    except (OSError, UnicodeError) as error:
        print(f"읽지 못했습니다: {error}", file=sys.stderr)
        return 3
    if not before.strip() or not after.strip():
        print("빈 파일입니다.", file=sys.stderr)
        return 3
    fail, review = compare(before, after)
    for label, rows in (("FAIL", fail), ("REVIEW", review)):
        for row in rows:
            print(f"{label}  {row}")
    if not fail and not review:
        print("기계로 잡히는 변화가 없습니다. 뜻이 같은지는 문장별로 직접 보십시오.")
    return 2 if fail else 1 if review else 0


if __name__ == "__main__":
    sys.exit(main())
