---
name: meta-styling-v2
description: |
  Revise an English draft so that its structure and wording follow reference papers whose style has
  already been extracted (an extraction-style-v2 corpus), without changing what it says. Applies what
  fits, and checks that every value, unit, citation, and term is kept. Use for "문체 교정", "스타일
  맞춰줘", "톤 맞춰줘", "이 코퍼스로 고쳐줘", "이 카드로 고쳐줘", "style revision", "apply style corpus",
  "apply style card". Prefer this over meta-styling when both are installed. Not for building a corpus
  (extraction-style-v2), whether the argument holds ("리뷰", "점검", "논증": meta-review-v2), rewriting
  without a corpus (meta-rewriting), removing AI traces (meta-rewriting-antiai), or Korean prose
  (meta-rewriting-korean).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent]
---

# Meta-Styling V2

Make the draft read like the reference papers while it says exactly what it said. The corpus is the
evidence, and the draft's meaning is fixed. A difference from a reference paper is an observation. It
becomes an edit only when it fits what the sentence does, what the draft already contains, and what the
author has decided.

Talk to the author in their language, Korean by default. Give one recommended revision. Offer an
alternative only when they ask for a comparison or two supported choices really differ.

## Principles

- **The author's decisions beat the corpus.** That covers what they say now, the rules in `outline.md`,
  and rules written in the manuscript. A corpus habit that goes against one is reported, not applied.
- **How sure, how strong, and how far a claim goes is content.** `suggests` for `shows`, a dropped
  `may`, or an added `it is likely that` changes the claim. It is not a style edit.
- **Subject vocabulary never travels.** The reference papers' topic words, topic phrases, and glossary
  terms describe their subject, however many papers use them. Do not bring them in, and do not swap the
  draft's own terms for near-synonyms.
- **Nothing is invented.** If a structure needs a condition, mechanism, or limitation that the draft
  lacks, say so outside the text.
- **A number describes; it is not a target.** Do not edit to move sentence length or hedge counts.
- **Imitate the type of sentence, not its wording.** A phrase that recurs across papers may be used as
  it stands. A phrase that occurs once belongs to its author.

## Steps

### 1. Gather

- **The draft.** Pasted text, a file, or the section file the map names under `본문 파일`. Take only the
  manuscript prose. Notes, translations, and tables of evidence are context.
- **The map.** Look for `outline.md` beside the draft and in the working folder. Read what bears on this
  section: `집필 설정` (journal, terms, tense, words not to use), the paragraph's claim and `집필 메모:`,
  and `쓰지 않기로 한 것`. Where decisions are dated, the latest wins. If you cannot tell which is
  current, ask.
- **The corpus.** The folder that holds `papers/`: the one the author names, or one in the working
  folder. If there are several, ask which. If there is none, say that `extraction-style-v2` builds one.
  Do not start an extraction or substitute other papers.
- **The journal**, from the request, `집필 설정`, or the manuscript. If the corpus mixes journals and
  none is stated, ask once, with "no particular journal" as an answer.

Stop if the prose or the corpus is Korean, and name `meta-rewriting-korean`. Judge by the prose, not by
the notes around it.

Make a run folder `run/<draft-name>/<YYYYMMDD-HHMMSS>/` beside the draft. Save the prose in it as
`0-draft.prose.txt`, unchanged and without headers or notes. Leave marks such as `[author: …]` and
`[missing: …]` where they stand. Do not change the author's own file.

### 2. Choose what to compare with

Read `references/evidence.md`, section 1. In short: counts come from every paper that has the section,
by script. Structure is read closely in two or three papers. Tell the author in one line which papers,
and go on.

### 3. Read the draft before the references

For each paragraph write what it does and how it leads to the next. For each sentence write its role
and its frame code. `references/frame-codes.md` has the labels and codes. List the draft's technical terms in `terms.txt`, one
per line. Do this before opening any finding about the references, because a draft read against a known
pattern seems to match it. Keep it in `notes.md`.

### 4. Compare and decide

Follow `references/evidence.md`, sections 2 and 3. Every edit goes into `notes.md` with its kind, its
place in the draft, its evidence, and what must not change. Apply it only if all three are true:

1. The reference passage does the same job as this one.
2. The draft's existing content is enough for it.
3. It agrees with the author's decisions.

### 5. Revise

Write the revised prose alone to `revision.txt`. Leave every sentence without an edit word for word. If
nothing is worth changing, return the original and say so. Sentences may be joined or reordered when
the argument and what supports what stay the same.

### 6. Check that the content is kept

Read `references/preservation.md`. Run the script, then compare the texts sentence by sentence, and
settle every row the script marks `REVIEW`. Both checks must pass before you recommend the revision.

### 7. Report

1. **비교한 논문.** Which papers were read closely and why those, how many papers the counts cover, and
   the journal. One or two sentences.
2. **주요 수정.** For each: before and after, why it fits here, and its support. For a wording change
   give the counts of both wordings.
3. **고친 글.** The complete text.
4. **넣을지 정해 주실 것.** Connectives or signposts the draft does not have, each as the exact
   sentence. They are not in the text.
5. **적용하지 않은 차이.** What the references do differently and why it was left, first anything about
   how a paragraph or section closes that needs content the draft lacks.
6. **내용 보존 확인.** The results of both checks and anything the author must look at. Say that
   citations were kept, not checked against their sources.

Leave out a part that has nothing in it. Name a place in words, not by internal numbers. Quote English
as it stands.

## After the report

- Change the author's file only when they accept the text. Read it again first, and replace only what
  they accepted.
- If they decide on a wording rule for the whole manuscript, offer to add it to `집필 설정`.
- For a follow-up on the same draft, reuse `notes.md` and check again whatever changed. A changed draft
  or another corpus starts a new run.
- When the author wants both a review and styling, review first with `meta-review-v2`, then style the
  accepted text.

---

**Version**: 6.0.0 (2026-12-23). Reworked from meta-styling 5.2.1. See `CHANGELOG.md`.
