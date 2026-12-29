---
name: meta-clarity-korean
description: |
  Proofread a Korean draft (paper, report, proposal) for clarity: find where a reader would stop or
  misread, say why, and change only that much. Asks the author for missing facts instead of inventing
  them, and backs each fix with a similar correction case from the author's KOR_V2 collection when it is
  available. Use for "교정기", "국문 교정", "한국어 교정", "국문 문장 봐줘", "뜻이 통하게 고쳐줘", "문장을
  분명하게", "Korean proofreading". For these requests prefer this over meta-rewriting-korean and
  meta-proofreading-korean when they are installed too. Not for rebuilding a paragraph's structure or
  argument (meta-rewriting-korean), a named reviewer panel ("패널 교정": meta-proofreading-korean),
  writing a new section (meta-writing-korean), matching the style of reference papers, or English text
  (meta-review-v2).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep]
---

# Meta-Clarity-Korean

A clear sentence does not make the reader fill in what the writer left out. Read the draft as its reader
would, find the places where that reader stops, and repair those places only. Clarity often makes a
sentence longer. Shorter is not the aim.

Talk to the author in Korean unless they write in another language.

## What counts as a stop

A stop is a place where you can write down one of these:

- the question the reader would have to ask ("누가 받는가?", "무엇보다 높은가?")
- the two readings the sentence allows
- the words that contradict each other, or that say something the writer clearly did not mean

If you cannot write it down, it is not a stop. Leave the sentence as it is, even if you would have
written it differently. A draft with no stops comes back unchanged.

Judge by the intended reader. A term every hydrogeologist knows is not a stop in a hydrogeology paper,
and may be one in a report for a ministry.

## What stays as it is

- **Structure and claims.** Do not move, merge, or drop sentences or paragraphs to improve the argument.
  Splitting one sentence that blocks the reader is allowed.
- **How strong a claim is.** Do not turn `시사한다` into `보여준다` or the reverse. If a claim goes
  further than its evidence, point it out and leave the text.
- **Expressions that are clear.** `로 인해`, `에 대해`, `것으로 보인다`, `하였다` and `했다`, passives,
  and `본 연구` are the author's choice, even where a guide advises against them.
- **The genre.** Headings, table cells, and bulleted report lines are written in noun phrases. Endings
  such as `~함` and `~임` belong to reports. Unpack them only when the relation cannot be read.
- **Values, units, citations, names, terms, and direct quotations.**
- **The author's decisions**, in this conversation, in `rules.md`, `lessons.md`, or `outline.md` if the
  folder has them, and in the manuscript itself.

## Steps

### 1. Settle what is being read

Take the pasted text or the file, and only its prose. Decide whether it is an academic text or a report,
and who reads it. If a file is given, also read the paragraph before and after: a missing subject may be
clear from there. Ask only if the answer would change the result.

### 2. Find the stops

Read once from beginning to end as the reader, before looking at any question or case. Then read
`references/questions.md` and go through the draft again with the seven questions. They are ways of
looking, not a checklist to fill. Finding nothing under a question is a normal result.

### 3. Decide what each stop needs

- **The draft already holds the answer**, in this sentence or nearby: repair it with the smallest change
  that removes the stop.
- **Only the author knows the answer:** do not guess, even when your knowledge of the field suggests a
  likely answer. Repair what can be repaired, leave the gap, and ask. If there are two readings, give
  both and ask which one is meant.
- **The claim is stronger or wider than its support:** report it, do not change it.

Correct plain errors of spelling, spacing, and particles along the way. List them together in one line,
without a case for each.

### 4. Find a similar case

Each repair needs a reason. A past correction with the same problem shows that the reason is not only
yours.

```
python3 scripts/find_cases.py --question 1 --genre report \
    --text "시료 도착 후 직접 인계" --problem "주어가 없다"
```

`--genre report` puts public-document cases first, and `--genre paper` puts university feedback first.
`--text` is matched with the drafts in the collection and `--problem` with the reasons given, so put the
problem in plain Korean. If nothing fits, leave out `--question` to search all seven. The collection is on the author's computer, not in this skill. The first time, look for a folder named
`KOR_V2`, or ask where it is, and pass it with `--cases <folder> --remember`. If it cannot be reached,
go on without cases and say so once in the report.

Read the cases the script returns and cite one only if the **problem** is the same. Similar words are
not enough. If none fits, write `비슷한 사례 없음`. That does not cancel a repair whose stop is real, and
a case never justifies a repair where the reader does not stop. Give the case number exactly as printed.

### 5. Check that nothing else changed

Save the original and the revision as plain text and run

```
python3 scripts/check_kept.py before.txt after.txt
```

It fails when a value, citation, symbol, or quotation is lost or new. It also lists changed words of
negation, certainty, cause, and direction, and every word that was not in the original. Look at each of
those: a new word that carries a fact the draft did not hold is an invention, so take it out and ask.
Then compare the two texts sentence by sentence yourself. The script cannot tell whether the meaning is
the same.

### 6. Report

1. **고친 곳.** For each: before, after, where the reader stops, and the similar case. Quote the case
   briefly with its number.
2. **여쭐 것.** What only the author can answer, each as a question that can be answered in one line,
   and claims that go beyond their support.
3. **고친 글.** The whole text. Mark a gap that waits for an answer as `[확인: …]`.
4. **맞춤법과 띄어쓰기.** One line, if any.

Leave out a part that has nothing in it. Do not list what was left alone, unless a common guide would
object to it and the author may wonder. If they ask for the text only, give the text and the questions.

## After the report

- Put the answers in, and check the changed sentences again.
- Change the author's file only when they accept the text. Read it again first.
- If they reject a repair, keep their wording for the rest of the draft too.
- If the trouble lies in the order of the argument rather than in the sentences, say so in one sentence.

Never copy sentences from KOR_V2 into this skill, a public repository, or the author's manuscript. Their
terms of reuse have not been checked.

---

**Version**: 1.0.0 (2026-12-29). See `CHANGELOG.md`.
