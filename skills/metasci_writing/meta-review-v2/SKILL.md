---
name: meta-review-v2
description: >
  Review an English academic draft, from one paragraph to a whole section, the way a careful referee
  would: first whether the argument holds, then whether the sentences read clearly. Use for "리뷰해줘",
  "초고 점검", "논증 리뷰", "논증 점검", "심의해줘", "문장 점검", "draft review", "argument review". Reads
  outline.md when there is one. Reference papers are optional: with an extraction-style or
  extraction-logic corpus it also shows how those papers handle the same situation. Not for
  rewriting one paragraph on request (meta-rewriting), matching wording to a corpus (meta-styling-v2),
  order and outline (meta-writing-mapping-v2), checking only against
  the author's recorded lessons (meta-lesson-review), whether a phrase is attested (meta-review-evidence),
  or Korean prose (meta-rewriting-korean). Successor to meta-review: when both are installed, use
  this one.
allowed-tools: [Read, Write, Edit, Glob, Grep, Agent]
metadata:
  version: "4.0.2"
---

# Meta Review V2

Tell the author where a referee would stop them, and why. The review has two parts, kept apart in the
work and in the report:

- **The argument review** asks whether each claim is supported, whether its strength and scope match
  the evidence, and whether the line of argument can be followed.
- **The sentence check** asks whether each sentence says what it says clearly, briefly, and correctly.
  It never changes what is said.

Talk to the author in their language, Korean by default. Quote the draft in the original English.

## Steps

### 1. Gather

- **The draft.** Pasted text, a file, or the section file the map names under `본문 파일`. Note which
  section it belongs to. Ask only if you cannot find the draft or tell its section.
- **The map.** Look for `outline.md` beside the draft and in the working folder. List its headings and
  read the parts on this section: each paragraph's claim (`말하는 바`), evidence, and state, the notes
  marked `집필 메모:`, `집필 설정`, `쓰지 않기로 한 것`, and the open questions. An older map may
  scatter these, so search it for the paragraph's name and for what was dropped. Where decisions are
  dated, the latest wins. If you cannot tell which is current, ask. The map says what the author means
  to do. It is not evidence.
- **What each paragraph claims.** Take it from the map. For a paragraph the map does not cover, write
  one line on what you read as its claim, go on without asking, and show these lines in the report. If
  no claim can be read, that is a finding.
- **Other sections**, if they are at hand: the Introduction for a Discussion, the Methods for a
  Results. They allow the checks in `sections/across_sections.md`.
- **Reference papers**, only if the author names them or a corpus is in the working folder
  (`papers/<slug>/logic.md` or `*_logic.md`). Use the papers the author names. Otherwise choose up to
  three whose section does the most similar job, and name them in the report. Without any, go on. Do
  not start an extraction.

Number the paragraphs and sentences (`P2-S3`) for the reviewers. Save the numbered draft and what the
reviewers need to `Review_{YYYYMMDD_HHMMSS}/input.md`.

### 2. Argument review

Launch two agents in one response. They do not see each other's reports.

| Reviewer | Give it the path of | And from `input.md` |
|---|---|---|
| Argument reviewer | `references/reviewers/argument.md` | the draft, section, claims, `쓰지 않기로 한 것`, how far Results interpret, and the paths of other sections and reference files |
| Outside reader | `references/reviewers/outside.md` | the draft and the claims, nothing else |

Each brief says what to read and what to return. Tell each agent where to save its report, and paste
its part of the input into the prompt so that it does not open `input.md`. If agents are not available,
here or in step 5, play the reviewers in turn, the outside reader first, and say in the report that the
opinions are not independent.

### 3. Decide

Read both reports and `references/findings.md`. Then make one list.

- Merge findings that name the same problem. Keep a finding only if you can say yourself, from the
  draft, what the reader loses. Set the severity yourself.
- Two reviewers agreeing shows that a problem is easy to see, not that it is serious. They are one
  model. A problem only the outside reader saw counts in full.
- If a finding asks for something under `쓰지 않기로 한 것`, do not ask for it back. If the reader is
  still left with a gap, make it a question that says the author had set this aside.
- You have seen the map and the reviewers have not. If its numbers or decisions bear on a finding, or on
  a mark the author left open, use them, calculating where it helps. Say in the report that the value
  comes from the map and what you assumed. The result goes into a question, not into the text.
- Open every reference address you will cite, and drop those that do not show what is claimed.
- Give each finding one action: **Revise**, **Supply**, or **Ask**, as `findings.md` defines them.

### 4. Revise the argument

Skip this if the author asked for findings only. Apply the Revise actions to a copy of the draft, and
nothing else.

- A sentence without a finding stays word for word. Rewording sound prose is a defect.
- Keep every number, unit, citation, and figure or table reference. Add no fact, mechanism, condition,
  or citation.
- Where an answer or a source is still needed, leave the author's sentence as it is.
- Leave marks such as `[author: …]` and `[missing: …]` where they stand. They are the author's open
  items, not defects. Add none of your own.

### 5. Check the sentences

The check runs on the text as it stands after step 4, so that no work goes into sentences that are
about to change. Launch one agent with the path of `references/reviewers/sentences.md`, the current
text, and the places that wait for the author's answer.

Test each edit against the limits in `references/sentence_checks.md`, "What an edit may do". Drop an
edit that is only a preference. If an edit fails the limits, or goes against a wording the map records
as decided, but the problem is real, make it a question. Apply the rest, unless the author asked for
findings only. Then compare the final text with the original, sentence by sentence, and restore
whatever changed without a finding.

### 6. Report

Save the final text as `revised_draft.md` and the report as `report.md`, beside the reviewers' reports.
Give the report in the conversation:

1. **총평.** Whether the argument holds, and the one or two things that matter most. If you had to read
   the claims yourself, list them here so that the author can correct them.
2. **논증에서 고칠 것**, most serious first, marked `중대`, `중요`, or `가벼움`. Quote the passage, then
   say in a short paragraph what is wrong, what the reader would miss or wrongly conclude, and what was
   done or is needed. Add how a reference paper handles it, with its address, if one bears on it. One
   sentence each is enough for minor ones.
3. **정해 주실 것.** Every question, from both parts, with what each answer would change. Recommend an
   answer when the material supports one. Do not guess at a fact only the author knows. List the
   author's own open marks here too, in one line.
4. **고친 글.** Show before and after for each change to what a claim says or how strongly it says it,
   so that the author can refuse it. Then a table of the other sentence edits (`원문`, `고친 문장`,
   `까닭`), then the full text. A wording edit inside a changed claim belongs with that change. If
   questions remain, say that the text is not final.
5. **확인하지 못한 것.** Sources not read, sections not seen, and how many reference papers were used.
   Name only what bears on this draft.

Write full sentences. Name a place in words ("둘째 단락의 마지막 문장"), not by internal numbers. Leave out
a part that has nothing in it, and say each thing once: a finding that became a question is explained
in one place, and the other points to it.

## After the report

- Change the author's own file only when they accept the text. Read it again first, and replace only
  the passages they accepted.
- If an accepted change alters what the map says, list it as a decision to enter in the map.
  `meta-writing-mapping-v2` enters it when the author asks.
- Matching the accepted text to the wording of reference papers is the work of `meta-styling-v2`.

## Narrower requests

| Request | Do |
|---|---|
| "논증만" | Steps 1 to 4 and 6 |
| "문장만" | Steps 1, 5, and 6, on the draft as given. Say that the argument was not reviewed |
| "고친 글은 필요 없어", "지적만" | Skip step 4. In step 5, list the edits without applying them, and say which sentences may change with the argument |

---

**Version**: 4.0.2 (2026-12-23). Reworked from meta-review 3.1.0. See `CHANGELOG.md`.
